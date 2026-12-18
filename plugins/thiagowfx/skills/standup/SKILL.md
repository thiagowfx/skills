---
name: standup
description: Generate a standup meeting summary from recent work — the Obsidian agent journal (primary source), GitHub PR/commit activity, and Slack discussions. Use whenever the user says "/standup", "summarize my sessions", "standup summary", "what did I do yesterday", "daily summary", "prep for standup", or wants a recap of the last day or 24 hours of work. Supports a focus filter (e.g. "focus on a given project").
---

Build a short standup-ready summary of the user's recent work.

## Sources (in priority order)

1. **Obsidian agent journal** (primary, always available): session notes under
   `98 agents/sessions/YYYY-MM/` inside the user's Obsidian vault. Locate the
   vault first, e.g. `find ~/Documents -maxdepth 2 -type d -name '98 agents'`.
   Each note has an `## Outcome` section with what shipped (commits, PRs,
   verifications). This is the richest source — it captures work `gh` cannot
   see (uncommitted changes, docs, investigations, decisions).
2. **GitHub activity** (secondary): PRs and commits authored by the user. Adds
   merge/close events that happened after a session note was written. Honor
   `GH_HOST` for GitHub Enterprise; default to github.com.
3. **Slack** (required when Slack MCP tools are available): high-signal
   messages the user sent in team channels. Skip DMs and noise ("ack", "thanks",
   "+1", emoji-only).

Skip a source only when its tools are unavailable or it errors. When you skip
one, say which source and why in the reply.

## Time window

- Default "last 24h": `find '<vault>/98 agents/sessions' -type f -name '*.md' -mtime -1`.
- **Time-of-day rule** (when the user says "yesterday" or runs this in the
  morning for a morning standup): before 12:00 local → cover the previous day;
  at/after 12:00 → cover today. Derive the day from the session-note filenames
  (`YYYY-MM-DD HHMM - slug.md`), not only mtimes.
- **Last-workday rule**: when the time-of-day rule lands on a Monday morning,
  "the previous day" is the previous Friday, not Sunday — nobody stands up
  about the weekend. Same for the morning after a holiday: cover the last
  workday.
- When the user names a specific day or range, honor it exactly.

## Scope

- Cover project work only: the work that matters to the team at standup.
- Exclude personal and productivity affairs: dotfiles, editor and shell
  config, personal tooling, personal repos, environment setup, and skill or
  harness maintenance. These do not belong in the summary even when the
  session notes and `gh` queries surface them.
- Apply the exclusion at collection time: skip matching session notes, PRs,
  commits, and Slack threads. Do not list them and then filter later.
- When in doubt, leave the item out.

## Instructions

1. **List session notes** in the window (filenames are chronological and
   self-describing: `YYYY-MM-DD HHMM - slug.md`).
2. **Read the `## Outcome` section** of each note (plus `## Open questions /
   next steps` if present — it feeds the "Next" line). Use a loop with
   `sed -n '/^## Outcome/,/^## /p'`. Batch; do not read each note in full
   unless the outcome is ambiguous.
3. **GitHub activity** (secondary):

   ```bash
   gh search prs --author="@me" --updated=">=$START_DATE" --json title,state,url,repository,isDraft
   gh search commits --author="@me" --committer-date=">=$START_DATE" --json repository,commit,url
   ```

   Set `GH_HOST` first if the user works on a GitHub Enterprise host. Only PRs
   authored by the user; ignore reviews/mentions of others' PRs and automated
   merge commits. Skip draft PRs (`isDraft: true`) unless the user explicitly
   asked to include drafts.
4. **Slack** (required when Slack MCP tools are available): search
   `from:<@me> after:<START_DATE>`, group by channel/thread, keep only
   substantive discussion or triage. Do not skip this step when the tools
   exist; "optional" applied only to tool availability.
5. **Group by theme or project** (e.g. infra, alerting, docs), not
   chronologically. Merge sessions that belong to the same thread of work into
   one bullet. Lead each bullet with the theme in bold.
6. **One line per bullet**: what shipped + identifier (PR #, commit, ticket).
   Note the state when it matters for standup: merged, open, in review.
7. End with a **Next:** line: pending reviews, drafts to land, open questions.
8. **Write to the daily note** (default; skip when the user asks for chat
   only):
   - Target note date = covered date + 1 day — the day the standup is given.
     An evening run targets tomorrow's note, a morning run targets today's.
     macOS: `date -v+1d -j -f %Y-%m-%d <covered> +%Y-%m-%d`.
   - Read `<vault>/.obsidian/daily-notes.json` for the daily-note `folder`
     and `template`. Fall back to `obsidian daily:path` for the folder and
     `find <vault> -ipath '*templates*' -iname 'daily*'` for the template.
   - Target = `<folder>/<target date>.md`. If the file is missing, create
     it with the template's exact contents
     (`obsidian create path=<target> content=<template body>`), then say
     that you created it.
   - If the `# Stand-up` section already has content beyond the template
     placeholder, skip the write and say why. This covers running both in
     the evening and again the next morning.
   - Otherwise insert the bullets with a targeted file edit, directly under
     the `# Stand-up` heading, deleting the template placeholder line when
     present. Do not use `obsidian append heading=`: it lands at the end of
     the section, past `## Next day` and the `- - -` separator, and the
     CLI has no section-scoped insert.
   - Seed `## Next day` in the same edit: when it still holds only the
     template placeholder, replace the placeholder with the Next items as
     `*` bullets (one per item, no nesting). These are the candidates for
     tomorrow's standup. Same duplicate guard as `# Stand-up`: when the
     user already wrote content there, leave it alone.
   - Format = the note's house style: nested bullets, never a flat list.
     One parent bullet per theme, the theme's items as child bullets
     indented one tab under it, `*` markers throughout (the Daily
     template's style — check a recent filled daily note, e.g. the
     previous day's, when unsure). One child bullet per shipped item:
     never cram several items into one parent with continuation lines.
     The `Next:` content also becomes a `* Next` parent bullet with its
     items nested. Content = the grouped bullets only; no source
     citations, no Serendipity.
   - Do not add the `llm-generated` tag; this edits a user note.

## Focus filter

If the user gives a focus ("focus on <project>", "only <repo>"), keep the same
pipeline but include only matching sessions/PRs, and regroup by sub-theme
within that focus.

## Output rules

- A couple of bullets by default; more only if the day was genuinely dense.
  Standup is spoken — compress.
- Print to the chat and fill the daily note's stand-up section by default
  (step 8). Chat only when the user asks to skip the note.
- **macOS Notes app** (only if the user asks): append to the "Standup meeting"
  note after the "Daily notes" header. Write the entry as clean HTML
  (`<div>MM/DD:</div>` + `<ol><li>…</li></ol>`) to a temp file, insert via
  `osascript`, delete the temp file. No markdown — it does not render in
  Notes. Put URLs in parentheses.
- Cite sources per house style: session notes are a checked source; name the
  path or the `gh` command, not memory.
- List which sources ran (journal, GitHub, Slack). If a source was skipped,
  name it and the reason (tools unavailable, error).
