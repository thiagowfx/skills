#!/usr/bin/env python3
"""Mechanical health checks for an Obsidian vault. Read-only; stdlib only.

Usage: lint.py VAULT [--agents-dir "98 agents"] [--templates-dir "99 assets/templates"]
                     [--stale-days 21] [--json]
"""

import argparse
import datetime
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

LINK = re.compile(r"!?\[\[([^\]|#^]+)(?:[#^][^\]|]*)?(?:\|[^\]]*)?\]\]")
FENCE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")
DATE_ONLY = re.compile(r"\d{4}-\d{2}-\d{2}")
SESSION_DATE = re.compile(r"\[\[(\d{4}-\d{2}-\d{2}) \d{4}")


def split_frontmatter(text):
    if not text.startswith("---\n"):
        return "", text
    end = text.find("\n---", 4)
    if end == -1:
        return "", text
    return text[4:end], text[end + 4 :]


def fm_value(fm, key):
    m = re.search(rf"^{re.escape(key)}:[ \t]*(.*)$", fm, re.M)
    return m.group(1).strip() if m else None


def links_in(text):
    # Frontmatter links count (Obsidian resolves them in properties); code does not.
    body = INLINE_CODE.sub("", FENCE.sub("", text))
    return [m.group(1).strip() for m in LINK.finditer(body)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vault", type=Path)
    ap.add_argument("--agents-dir", default="98 agents")
    ap.add_argument("--templates-dir", default="99 assets/templates")
    ap.add_argument("--stale-days", type=int, default=21)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    vault = args.vault.expanduser().resolve()
    if not vault.is_dir():
        sys.exit(f"not a directory: {vault}")
    today = datetime.date.today()

    files = [p for p in vault.rglob("*") if p.is_file() and not any(part.startswith(".") for part in p.relative_to(vault).parts)]
    notes = [p for p in files if p.suffix == ".md"]
    by_stem = defaultdict(list)
    for p in files:
        # Obsidian resolves link targets case-insensitively.
        by_stem[(p.stem if p.suffix == ".md" else p.name).lower()].append(p)
    rel_paths = {str(p.relative_to(vault).with_suffix("")).lower() for p in notes} | {str(p.relative_to(vault)).lower() for p in files}
    templates = vault / args.templates_dir

    texts = {p: p.read_text(errors="replace") for p in notes}
    inbound = defaultdict(int)
    findings = defaultdict(list)

    for p, text in texts.items():
        rel = str(p.relative_to(vault))
        in_templates = templates in p.parents
        for target in links_in(text):
            key = target.split("/")[-1].lower()
            if target.lower() in rel_paths or key in by_stem:
                for q in by_stem.get(key, []):
                    if q != p:
                        inbound[q] += 1
            elif not in_templates and not DATE_ONLY.fullmatch(key):
                findings["unresolved_link"].append({"note": rel, "target": target})

    agents = vault / args.agents_dir
    topics_dir = agents / "topics"
    sessions_dir = agents / "sessions"

    if topics_dir.is_dir():
        for p in sorted(topics_dir.iterdir()):
            rel = str(p.relative_to(vault))
            if p.is_dir():
                continue
            if p.suffix != ".md":
                findings["junk_file"].append({"note": rel, "detail": f"non-markdown file, {p.stat().st_size} bytes"})
                continue
            text = texts[p]
            fm, body = split_frontmatter(text)
            if not body.strip():
                findings["junk_file"].append({"note": rel, "detail": "empty note"})
            if fm_value(fm, "type") != "agent-topic":
                findings["frontmatter"].append({"note": rel, "detail": "type is not agent-topic"})
            status = fm_value(fm, "status")
            if status not in ("active", "dormant", "done"):
                findings["frontmatter"].append({"note": rel, "detail": f"status is {status!r}"})
            if "llm-generated" not in (fm_value(fm, "tags") or ""):
                findings["frontmatter"].append({"note": rel, "detail": "tags lack llm-generated"})
            stale_after = fm_value(fm, "stale_after")
            if stale_after:
                try:
                    if datetime.date.fromisoformat(stale_after) < today:
                        findings["past_stale_after"].append({"note": rel, "detail": stale_after})
                except ValueError:
                    findings["frontmatter"].append({"note": rel, "detail": f"bad stale_after {stale_after!r}"})
            if not fm_value(fm, "verified_at"):
                findings["no_verified_at"].append({"note": rel})
            if inbound[p] == 0:
                findings["orphan_topic"].append({"note": rel})
            sessions = body.split("## Sessions", 1)
            dates = SESSION_DATE.findall(sessions[1]) if len(sessions) > 1 else []
            if not dates:
                findings["no_sessions"].append({"note": rel})
            elif status == "active":
                last = max(dates)
                age = (today - datetime.date.fromisoformat(last)).days
                if age > args.stale_days:
                    findings["stale_active"].append({"note": rel, "detail": f"last session {last} ({age}d)"})

    reports_dir = agents / "reports"
    reports = {q.stem.lower() for q in reports_dir.rglob("*.md")} if reports_dir.is_dir() else set()
    if sessions_dir.is_dir():
        for p in sorted(sessions_dir.rglob("*.md")):
            rel = str(p.relative_to(vault))
            fm, _ = split_frontmatter(texts[p])
            topic = fm_value(fm, "topic")
            # A research session that links its report needs no topic.
            if topic is None and any(l.split("/")[-1].lower() in reports for l in links_in(texts[p])):
                continue
            if fm_value(fm, "topics") is not None:
                findings["session_topic"].append({"note": rel, "detail": "uses topics: instead of topic:"})
            elif not topic or "[[" not in topic:
                findings["session_topic"].append({"note": rel, "detail": f"topic is {topic!r}, want a wikilink"})

    summary = {k: len(v) for k, v in sorted(findings.items())}
    if args.json:
        json.dump({"vault": str(vault), "date": str(today), "summary": summary, "findings": findings}, sys.stdout, indent=2)
        print()
        return
    print(f"vault: {vault}  notes: {len(notes)}  date: {today}")
    for k, n in summary.items():
        print(f"\n## {k} ({n})")
        for f in findings[k]:
            detail = f.get("target") or f.get("detail") or ""
            print(f"- {f['note']}" + (f"  ->  {detail}" if detail else ""))


if __name__ == "__main__":
    main()
