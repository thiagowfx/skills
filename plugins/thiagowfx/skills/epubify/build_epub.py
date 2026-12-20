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
"""
import argparse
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
"""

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
    for i, f in enumerate(files, 1):
        text = f.read_text(encoding="utf-8")
        title = chapter_title(f, text)
        html = render_markdown(text)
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
    print(f"wrote {args.out} ({len(chapters)} chapters, renderer: {renderer})")


if __name__ == "__main__":
    main()
