---
name: epubify
description: Turn content into an EPUB e-book — session findings, a lesson or tutorial, a set of notes, markdown files, or any prose the user wants as a readable book. Use whenever the user says "epubify", "/epubify", "make an EPUB", "turn this into an e-book", "export this as EPUB", or wants durable long-form content packaged for an e-reader (Books, Kindle, and similar).
---

# epubify

Package content as an EPUB e-book. The input is whatever the user names: the current
session's findings, a topic they describe, or existing markdown/text files. The output
is one `.epub` file plus the build script that produced it, so it can be regenerated.

## Steps

1. **Scope the book.** Identify the source content and the audience. If the user named
   files, read them. If the content is the session, gather what the session produced. If
   the topic is a codebase or system, read the actual sources first — do not write book
   content from memory when you can check.
2. **Outline the chapters.** 4-10 chapters is a good book. One idea per chapter, ordered
   so a reader can start at zero. Confirm the outline only if the scope is ambiguous;
   otherwise proceed.
3. **Write the chapters as markdown.** One file per chapter, named `01-slug.md`,
   `02-slug.md`, ... in a fresh scratch directory (the session scratch directory, with a
   slug for the book). Each file starts with one `#` H1 — that becomes the chapter
   title. Fenced code blocks and markdown tables are supported. Keep the prose in the
   user's preferred register; write to be read on an e-reader, so favor short sections
   and self-contained chapters over cross-references.
4. **Build.** Run the bundled `build_epub.py` (next to this SKILL.md) with uv:

   ```bash
   uv run --with ebooklib --with markdown \
     <skill dir>/build_epub.py --title "Book Title" --author "Author" \
     --out <scratch>/book-title.epub <scratch>/chapters/
   ```

   Pandoc is optional: the script uses it for markdown rendering when it is on PATH
   (better tables and typography) and falls back to the python `markdown` package
   otherwise. The build line above works in both cases — `uv` supplies the fallback.
5. **Validate.** Check the EPUB structure before reporting:

   ```bash
   python3 -c "
   import zipfile
   z = zipfile.ZipFile('<path>.epub')
   assert z.namelist()[0] == 'mimetype'
   assert z.read('mimetype') == b'application/epub+zip'
   print('EPUB structure OK')"
   ```

   Optionally open it once (`open <path>.epub` on macOS opens it in the default e-reader) or inspect
   with `unzip -l`.
6. **Report.** State the EPUB path, the chapter list, and the exact command to rebuild
   it. Keep the chapter markdown and the build command in the scratch directory so the
   user can tweak a chapter and rebuild.

## Guidelines

- Ground every factual claim in sources you checked this session (files, commands,
  docs). A book amplifies errors; verify before you write.
- Diagrams: EPUB readers do not render mermaid. Use monospace ASCII diagrams in fenced
  blocks, or generate images and embed them (extend the script if needed).
- Long source material: condense, do not copy wholesale. A book is a synthesis, not a
  dump.
- The user's `AGENTS.md` conventions apply to the prose (voice, tone, comment rules do
  not apply — this is a document, not code).

## build_epub.py interface

- Inputs: markdown files and/or directories. Directories contribute their `*.md` files
  in sorted order — prefix with `01-`, `02-` to control chapter order.
- Chapter title: first `#` H1 in the file, else the file name.
- Markdown rendering: pandoc when installed, else the python `markdown` package
  (fenced code, tables, TOC extensions). The renderer used is printed at the end.
- `--title` (required), `--author`, `--out` (required), `--id` (optional EPUB
  identifier).
- Includes a default stylesheet (serif body, shaded `pre`, bordered tables). Edit the
  `CSS` constant in the script for a different look.
