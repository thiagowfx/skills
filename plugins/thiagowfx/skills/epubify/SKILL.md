---
name: epubify
description: Turn content into an instructional EPUB e-book in the style of a good O'Reilly title — a running example, chapters that teach by doing, tested listings with real output, callouts, summaries, and exercises. Sources include session findings, a lesson or tutorial, a set of notes, markdown files, or any topic the user wants as a readable book. Use whenever the user says "epubify", "/epubify", "make an EPUB", "turn this into an e-book", "export this as EPUB", "write a book about", or wants durable long-form content packaged for an e-reader (Books, Kindle, and similar). With no arguments, the source is the current session's findings.
---

# epubify

Write and package an instructional e-book. The model is a good O'Reilly title: it knows
who it is for, teaches by doing, and leaves the reader able to do something they could
not do before. The input is whatever the user names: the current session's findings, a
topic they describe, or existing markdown/text files. No arguments: the source is the
current session's findings. The output is one `.epub` file,
plus the chapter markdown and the build command that produced it, so it can be rebuilt.

A book is not a report. A report says what is true. A book makes the reader able to act
on it. Every decision below follows from that difference.

## Steps

1. **Define the reader and the promise.** Before you outline, write down three things:
   - *Who* the book is for (role, experience), and what they already know.
   - *What* they can do after the last page — one sentence, with a verb: "deploy",
     "debug", "design", not "understand".
   - *Prerequisites*: tools, versions, accounts, background knowledge.

   These steer the writing. They do not become pages.

   If the user named files, read them. If the content is the session, gather what the
   session produced. If the topic is a codebase or system, read the actual sources
   first — do not write book content from memory when you can check. Ask about the
   reader only if the sources do not make it clear.

2. **Pick the shape.** Choose one and say which:
   - *Tutorial* (Learning X, Head First): one project that grows chapter by chapter.
     Best when the reader starts from zero.
   - *Guide* (X: The Definitive Guide, X in Action): concepts in dependency order, each
     with worked examples. Best for a system or a codebase.
   - *Cookbook* (X Cookbook): independent recipes, each Problem / Solution / Discussion
     / See Also. Best for a set of tasks the reader already faces.

3. **Choose a running example.** One concrete, realistic artifact that the chapters
   build on: a service, a repo, a config, a dataset. Prefer one from the user's own
   context. A running example lets each chapter add one idea to something the reader
   already knows, instead of starting over with a toy.

4. **Outline.** 4-10 chapters, and appendices only when the book needs them. No
   boilerplate front matter: no preface, no "who this book is for", no "conventions used
   in this book". One learning objective per chapter. Order by dependency: never use a
   concept before the chapter that introduces it. Confirm the outline only if the scope
   is ambiguous; otherwise proceed.

   The book can open with a short context chapter (`01-context.md`) for a reader from
   an adjacent field, for example a developer who reads an SRE book, or an SRE from
   another team. It answers what the system or domain is, what problem it solves, where
   it sits among the things the reader already knows, and the handful of terms the rest
   of the book uses. Plain prose and one diagram, no listings, a few pages at most. Skip
   it when every likely reader already knows the domain.

   The first hands-on chapter gets the reader to a working result fast (the "hello
   world" moment). When the reader must install something first, that chapter does it
   as its first step. Deeper theory comes after the reader has something running.

5. **Write the chapters as markdown.** One file per chapter in a fresh scratch directory
   (the session scratch directory, with a slug for the book): `01-slug.md`,
   `02-slug.md`, ..., `90-appendix-a-slug.md`. Each file starts with one `#` H1 — that
   becomes the chapter title. Follow the chapter anatomy and the style rules below.

6. **Test every listing.** Run each command and code sample this session, where it is
   safe to run, and paste the real output. Fix the prose when the output disagrees with
   it. Mark any listing you could not run as untested, in the text, next to the listing.

7. **Build.** Run the bundled `build_epub.py` (next to this SKILL.md) with uv:

   ```bash
   uv run --with ebooklib --with markdown \
     <skill dir>/build_epub.py --title "Book Title" --author "Author" \
     --out <scratch>/book-title.epub <scratch>/chapters/
   ```

   Pandoc is optional: the script uses it for markdown rendering when it is on PATH
   (better tables, typography, and figure captions) and falls back to the python
   `markdown` package otherwise. The build line above works in both cases — `uv`
   supplies the fallback.

8. **Validate.** Check the EPUB structure:

   ```bash
   python3 -c "
   import zipfile
   z = zipfile.ZipFile('<path>.epub')
   assert z.namelist()[0] == 'mimetype'
   assert z.read('mimetype') == b'application/epub+zip'
   print('EPUB structure OK')"
   ```

   Run `epubcheck <path>.epub` too when it is installed. Optionally open it once
   (`open <path>.epub` on macOS opens it in the default e-reader).

   Then do an instructional review pass over the markdown, as a technical reviewer would:
   - Is every term defined before, or where, it is first used?
   - Does every chapter deliver the objective its opening promised?
   - Can a reader who follows only the listings reach the final result?
   - Does every exercise have an answer in the appendix?

9. **Report.** State the EPUB path, the reader and promise from step 1, the chapter
   list, and the exact command to rebuild it. Keep the chapter markdown and the build
   command in the scratch directory so the user can tweak a chapter and rebuild.
   End the reply with the absolute EPUB filepath on its own line, so it can be copied
   or piped without parsing the report.

## Chapter anatomy

Each hands-on chapter follows the same pattern, so the reader always knows where they
are. The context chapter is the exception: no listings, no exercises.

1. **Opening.** A few sentences: the problem this chapter solves. No roadmap of the
   sections, no recap of the previous chapter.
2. **Body.** Short sections (`##`), each one idea. In each section: motivate the
   problem, show the listing, show its real output, then explain it. Show, then tell —
   the reader sees the thing work before the explanation.
3. **Summary.** A `## Summary` section with 3-6 bullets: what the reader learned and
   can now do. No new material.
4. **Exercises** (tutorials and guides). A `## Exercises` section with 2-4 tasks that
   apply the chapter to a variation of the running example. Put the answers in an
   appendix, not after the questions.

For a cookbook, each recipe is a `##` section with four `###` subsections: **Problem**
(one or two sentences, in the reader's words), **Solution** (the listing), **Discussion**
(how it works, trade-offs, when not to use it), **See Also** (related recipes, docs).

## Listings

- Complete and runnable. No `...` that hides a required line. If a listing is long,
  show the full file once, then show only the changed lines later and say so.
- Real output in its own fenced block, right after the command. Trim long output and
  mark the cut with `[...]`.
- Code annotations: put numbered markers in comments, `# (1)`, `# (2)`, in the code,
  then explain each in a numbered list right after the block. Do not explain code
  line by line in prose.
- Name the file at the top of each listing that belongs in a file, in a comment
  (`# app/config.yaml`), so the reader knows where it goes.

## Style

- *Italic* for a new term at its first use, with its definition in the same sentence.
  Add each such term to a glossary appendix when the book has more than a handful.
- `Constant width` for commands, file names, paths, identifiers, and values.
- Cross-reference by chapter number and title: "Chapter 3, *Deploying the Service*".
  Keep cross-references few — each chapter should stand on its own on an e-reader.
- Voice: walk through steps in the first person plural ("we create the file"). Apply
  the user's own voice and tone conventions on top, when they have them.
- Callouts, in the GitHub alert syntax. The build script styles them; use at most
  three per chapter, or they stop being noticed:

  ```markdown
  > [!TIP]
  > A shortcut or a better way to do the step.
  ```

  - `NOTE`: useful context or a side fact.
  - `TIP`: a shortcut or a better way.
  - `IMPORTANT`: a fact the reader must not miss.
  - `WARNING`: an action that can break something or lose data.
  - `CAUTION`: a security or production risk.

## Back matter

Add appendices when they help, as their own chapter files at the end:

- **Answers to Exercises**, by chapter.
- **Glossary** of the italicized terms, alphabetical.
- **Quick Reference**: the commands and options the book used, in one table.
- **Further Reading**: the docs, specs, and sources you checked, with a stable URL each.

## Guidelines

- Ground every factual claim in sources you checked this session (files, commands,
  docs). A book amplifies errors; verify before you write.
- Figures: EPUB readers do not render mermaid. Use monospace ASCII diagrams in fenced
  blocks, or generate image files and reference them with `![Caption](figures/x.png)`,
  paths relative to the chapter file. The script embeds local images. Refer to each
  figure in the text before it appears.
- Long source material: condense, do not copy wholesale. A book is a synthesis, not a
  dump. Cut anything that does not serve the promise from step 1.
- The user's `AGENTS.md` conventions apply to the prose (voice, tone). Code comment rules
  do not apply — this is a document, not code.

## build_epub.py interface

- Inputs: markdown files and/or directories. Directories contribute their `*.md` files
  in sorted order — prefix with `01-`, `02-` to control chapter order.
- Chapter title: first `#` H1 in the file, else the file name.
- Markdown rendering: pandoc when installed, else the python `markdown` package
  (fenced code, tables, TOC extensions). The renderer used is printed at the end.
- Callouts: `> [!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]` at the
  start of a blockquote become styled boxes with a label. The callout ends at the first
  line that does not start with `>`. The syntax is left alone inside fenced code.
- Images: local image paths are resolved relative to the chapter file and embedded.
  Absolute URLs are left as they are; most e-readers do not fetch them.
- `--title` (required), `--author`, `--out` (required), `--id` (optional EPUB
  identifier).
- Includes a default stylesheet (serif body, shaded `pre`, bordered tables, callout
  boxes). Edit the `CSS` constant in the script for a different look.
