---
name: uncomment
description: Purge code comments that do not earn their place. Classifies every comment in scope (tautology, stale, excuse, decision record, keep), deletes or moves each one, and estimates the lines shed. With no arguments, the scope is the entire codebase. Use when the user says "uncomment", "/uncomment", "delete comments", "/delete-comment", "comment purge", "clean up the comments", "too many comments", or "comments considered harmful".
argument-hint: "[files or directory]"
---

Review every code comment in scope: $ARGUMENTS

## Scope

No arguments: the entire codebase. When the user names files or directories, use those.
Skip vendored and generated files.

## 1. Classify

Read the code around each comment before you judge it. Each comment gets one category:

| Category | Meaning | Action |
| --- | --- | --- |
| Tautology | Repeats what the code already shows | Delete |
| Stale | Refers to code or behavior that no longer exists | Delete |
| Excuse | Justifies a hack that should be fixed | Replace with a one-line TODO that links an issue |
| Decision record | Explains an important, non-obvious design choice | Move to an ADR, then delete |
| Keep | Local invariant, warning, or why-not that the reader needs at that line | Keep, shortened to one line when possible |

Always keep:

- shebangs, license headers, and encoding lines
- tool directives (`shellcheck`, `noqa`, `nolint`, `//go:build`, `# type:`, and the like)
- public API documentation that tooling or callers read

Check the code before calling a comment stale. When in doubt, keep it.

## 2. Act

- Excuses: group related ones into one issue. Search for an existing issue first. Show the
  drafts and file only after the user approves them. Use the repo's tracker and TODO
  convention. Until the issue exists, leave the comment in place.
- Decision records: follow the repo's ADR layout, or use `docs/adr/NNNN-title.md`. One ADR
  per decision, not per comment.
- Change comments only; leave the code as it is.

## 3. Verify

- Read the diff: only comments and ADRs changed.
- Run the tests and linters.

## 4. Report

- Comments per category, and what happened to each category.
- Lines shed in this change.
- Estimate of the lines still to shed if every comment went: count comment lines with
  `tokei` or `cloc`, and give it as a share of total lines. It is an upper limit, because
  some comments stay.
- Issue drafts and ADR paths.
