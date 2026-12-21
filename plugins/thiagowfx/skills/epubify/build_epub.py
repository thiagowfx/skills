#!/usr/bin/env python3
"""Build an EPUB from a set of markdown chapter files.

Usage:
    uv run --with ebooklib --with markdown build_epub.py \
        --title "My Book" [--author "Name"] --out book.epub chapters/

Each .md file in the input directory (sorted by name, so prefix with 01-, 02-, ...)
becomes one chapter. The chapter title is the first H1 in the file, else the file name.
Explicit files also work: `build_epub.py --title T --out b.epub intro.md part1.md`.

Markdown is rendered with pandoc when it is on PATH (better tables, footnotes, smart
punctuation); otherwise the script falls back to the python `markdown` package.

Callouts use the GitHub alert syntax and work with both renderers:

    > [!TIP]
    > Text of the tip.

Kinds: NOTE, TIP, IMPORTANT, WARNING, CAUTION. Local images (`![Caption](fig.png)`,
path relative to the chapter file) are embedded in the EPUB.
"""
import argparse
import mimetypes
import re
import shutil
import subprocess
import sys
from pathlib import Path

from ebooklib import epub

CSS = b"""
body { font-family: serif; line-height: 1.5; }
pre { font-family: monospace; font-size: 0.85em; white-space: pre-wrap;
      background: #f4f4f4; padding: 0.6em; }
code { font-family: monospace; font-size: 0.9em; }
table { border-collapse: collapse; }
th, td { border: 1px solid #999; padding: 0.3em 0.6em; }
img { max-width: 100%; }
figure { margin: 1em 0; text-align: center; }
figcaption { font-style: italic; font-size: 0.9em; }
div.callout { margin: 1em 0; padding: 0.4em 0.8em; border-left: 4px solid #2b6cb0;
               background: #f7f7f7; }
div.callout p.callout-label { font-family: sans-serif; font-weight: bold; font-size: 0.85em;
                              text-transform: uppercase; margin: 0.2em 0; }
div.important { border-left-color: #6b46c1; }
div.warning, div.caution { border-left-color: #c05621; }
"""

CALLOUT_RE = re.compile(r"^> ?\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", re.IGNORECASE)
FENCE_RE = re.compile(r"^\s*(```|~~~)")
IMG_SRC_RE = re.compile(r'(<img\b[^>]*?\bsrc=")([^"]+)(")')

MD_EXTENSIONS = ["fenced_code", "tables", "toc"]

USE_PANDOC = shutil.which("pandoc") is not None


def render_markdown(text: str) -> str:
    if USE_PANDOC:
        out = subprocess.run(
            ["pandoc", "-f", "markdown", "-t", "html"],
            input=text, capture_output=True, text=True, check=True,
        )
        return out.stdout
    import markdown
    return markdown.markdown(text, extensions=MD_EXTENSIONS)


def render_callout(kind: str, body: list[str]) -> str:
    inner = render_markdown("\n".join(body))
    return (f'<div class="callout {kind}">\n'
            f'<p class="callout-label">{kind.capitalize()}</p>\n{inner}</div>')


def render_chapter(text: str) -> str:
    """Render markdown; each callout block is rendered on its own, then spliced in."""
    lines = text.splitlines()
    out: list[str] = []
    callouts: list[str] = []
    fence = None
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        marker = FENCE_RE.match(line)
        if marker and (fence is None or marker.group(1) == fence):
            fence = None if fence else marker.group(1)
        m = None if fence else CALLOUT_RE.match(line)
        if not m:
            out.append(line)
            continue
        body = [m.group(2)]
        while i < len(lines) and lines[i].startswith(">"):
            body.append(re.sub(r"^> ?", "", lines[i]))
            i += 1
        callouts.append(render_callout(m.group(1).lower(), body))
        out += ["", f"CALLOUTPLACEHOLDER{len(callouts) - 1}", ""]
    html = render_markdown("\n".join(out))
    return re.sub(r"<p>CALLOUTPLACEHOLDER(\d+)</p>", lambda m: callouts[int(m.group(1))], html)


def embed_images(html: str, base: Path, book: epub.EpubBook, added: dict[Path, str]) -> str:
    def repl(m: re.Match) -> str:
        src = m.group(2)
        if re.match(r"^[a-z][a-z0-9+.-]*:", src, re.IGNORECASE):
            return m.group(0)
        path = (base / src).resolve()
        if not path.is_file():
            sys.exit(f"image not found: {src} (from {base})")
        if path not in added:
            name = f"images/{len(added) + 1:03d}-{path.name}"
            media_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            book.add_item(epub.EpubItem(uid=f"img{len(added) + 1}", file_name=name,
                                        media_type=media_type, content=path.read_bytes()))
            added[path] = name
        return f"{m.group(1)}{added[path]}{m.group(3)}"
    return IMG_SRC_RE.sub(repl, html)


def chapter_title(path: Path, text: str) -> str:
    m = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else path.stem


def collect_inputs(paths: list[Path]) -> list[Path]:
    files = []
    for p in paths:
        if p.is_dir():
            files.extend(sorted(p.glob("*.md")))
        elif p.is_file():
            files.append(p)
        else:
            sys.exit(f"no such file or directory: {p}")
    if not files:
        sys.exit("no markdown files found")
    return files


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+", type=Path, help="markdown files and/or directories")
    ap.add_argument("--title", required=True)
    ap.add_argument("--author", default="")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--id", default=None, help="EPUB identifier (default: derived from title)")
    args = ap.parse_args()

    files = collect_inputs(args.inputs)

    book = epub.EpubBook()
    book.set_identifier(args.id or re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-"))
    book.set_title(args.title)
    book.set_language("en")
    if args.author:
        book.add_author(args.author)

    css = epub.EpubItem(uid="style", file_name="style/epub.css",
                        media_type="text/css", content=CSS)
    book.add_item(css)

    chapters = []
    images: dict[Path, str] = {}
    for i, f in enumerate(files, 1):
        text = f.read_text(encoding="utf-8")
        title = chapter_title(f, text)
        html = render_chapter(text)
        html = embed_images(html, f.parent, book, images)
        ch = epub.EpubHtml(title=title, file_name=f"ch{i:02d}.xhtml", lang="en")
        ch.content = f"<html><body>{html}</body></html>"
        ch.add_item(css)
        book.add_item(ch)
        chapters.append(ch)

    book.toc = chapters
    book.spine = ["nav"] + chapters
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    args.out.parent.mkdir(parents=True, exist_ok=True)
    epub.write_epub(str(args.out), book)
    renderer = "pandoc" if USE_PANDOC else "python-markdown"
    print(f"wrote {args.out} ({len(chapters)} chapters, {len(images)} images, "
          f"renderer: {renderer})")


if __name__ == "__main__":
    main()
