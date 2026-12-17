---
name: obsidianlint
description: Health-check the user's Obsidian vault and fix what is safe to fix — broken or unresolved wikilinks, orphan notes, frontmatter that breaks the vault's own templates, junk files, stale topics marked active, facts past their re-verify date, and judgment checks like contradictions between notes and claims a newer session superseded. Use whenever the user says "/obsidianlint", "lint the vault", "lint my notes", "health-check Obsidian", "check my second brain", "find orphan notes", "find stale notes", "broken wikilinks", or wants the vault kept consistent as it grows. Counterpart to absorb, which writes findings in; this keeps what is there correct.
argument-hint: "optional: scope (a folder, a topic, or 'mechanical' for script checks only)"
---

Keep the vault healthy. A knowledge base rots when nobody does the bookkeeping: links break,
statuses go stale, notes contradict each other. This skill does that bookkeeping.

Two layers:

1. **Mechanical checks** — deterministic, run by `lint.py` next to this file. Cheap; run them
   every time.
2. **Judgment checks** — need an LLM to read notes. Costly; run them on a scope, not the whole
   vault.

## Step 1 — Locate the vault and read its conventions

1. Locate the vault: prefer the `obsidian` CLI (default vault), then the vault path in the
   user's global agent instructions, then ask.
2. Read the vault's own rules before judging anything against them: its README or index
   notes, the agent-journal README (e.g. `98 agents/README.md`) with its note templates, and
   the user's global agent instructions (frontmatter, tags, wikilink and date style).
3. The vault's conventions win over this skill's defaults. If the vault has no agent-journal
   directory, skip the checks that need one.

## Step 2 — Run the mechanical checks

```bash
python3 <skill-dir>/lint.py "<vault>" [--agents-dir "98 agents"] \
  [--templates-dir "99 assets/templates"] [--stale-days 21] [--json]
```

Read-only. It reports, per check:

| Check | Meaning | Default action |
| --- | --- | --- |
| `junk_file` | Empty note, or a non-markdown file in the topics folder | Delete when clearly accidental (0 bytes, no links to it) |
| `frontmatter` | Topic note breaks the template (`type`, `status`, `tags`) | Fix to match the template |
| `session_topic` | Session note has no `topic:` wikilink, or uses another key. A research session that wikilinks its report may omit `topic:` | Set `topic: "[[Topic]]"` (a list of wikilinks for several); for research sessions, a report wikilink is enough |
| `orphan_topic` | No note links to the topic | Find the cause (often a session frontmatter bug) and link it |
| `unresolved_link` | `[[Target]]` with no note behind it | Report only; often a deliberate placeholder (a person, a future note) |
| `stale_active` | `status: active`, but no session for N days | Propose a status; do not flip it silently |
| `past_stale_after` | Note is past its `stale_after` date | Re-verify the Facts, then update `verified_at` |
| `no_verified_at` | Topic has never recorded a verification date | Report the count; never backfill without verifying |

Link resolution follows Obsidian: case-insensitive, by file name or path, aliases and
headings stripped. Links inside code are ignored; date-only links (`[[YYYY-MM-DD]]`) count as
valid.

## Step 3 — Run the judgment checks (scoped)

Scope from the argument; default to topics that the mechanical pass flagged plus topics
touched in the last two weeks. For each note in scope:

- **Contradictions** — the topic note vs. its area note, or vs. its newest session. Which is
  right? Check the source (file, command, system) before you pick.
- **Superseded claims** — Open items a later session closed; Summary text that a later
  session changed.
- **Missing pages** — a concept or system named in several notes with no note of its own.
- **Status** — for each `stale_active` topic, read its Open items and propose `done`,
  `dormant`, or `active` with a one-line reason.
- **Duplicates** — two topics about the same thing; propose a merge.

Do not re-verify every fact in the vault; that is a per-topic job when the topic is next
touched.

## Step 4 — Fix

- **Apply directly** what is verified and mechanical: template fixes, session `topic:` links,
  a link for an orphan, a superseded Open item you checked against the source. Smallest
  correct edit; no rewrites of whole notes.
- **Propose, then wait for approval** before anything that loses information or encodes a
  judgment: deleting a non-empty note, merging topics, changing `status`, resolving a
  contradiction you could not verify. Batch the proposals in one table.
- Never touch human-voice notes beyond fixing a link, and never edit template files.
- Do not commit or push vault changes unless the user asks.

## Step 5 — Report

- A summary table: check, count before, count after.
- Each change: path and one line. Render vault paths as `obsidian://open?path=` links when the
  terminal supports it.
- The proposal table from Step 4, if any.
- When the vault has an agent journal, record the lint pass in the session note per its
  convention.
