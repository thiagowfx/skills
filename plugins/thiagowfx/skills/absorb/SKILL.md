---
name: absorb
description: Gather the findings of the current session into the user's Obsidian second brain, each in its proper place. Use when the user says "absorb", "absorb this", "save this to Obsidian", "put this in my second brain", "file these findings", or wants session learnings persisted to notes. Writes to the vault directly, without asking for review.
argument-hint: "optional: which findings to absorb (default: all of this session)"
---

Persist what this session learned into the user's Obsidian vault. Knowledge goes to the note where a future reader would look for it — not into a single dump file.

When the user names a target outside the vault (a docs tree, wiki, README, ADRs), use `extract-wisdom` instead; it writes wherever the user asks.

## Prime directive: write directly

Do not ask for permission or review before writing to the vault. Apply the changes. Report what you did afterwards.

## Step 1 — Collect the findings

Extract from the conversation:

- Facts learned and their source (checked: file/command/URL; or from memory).
- Decisions made and why.
- Commands, queries, and workarounds worth reusing.
- Gotchas, conflicts between sources, and open questions.

Skip chit-chat, failed attempts that taught nothing, and anything already recorded in the vault.
A finding that *contradicts* the vault is not "already recorded": it is the most valuable kind
(see Step 3).

## Step 1b — Nothing to absorb

When Step 1 finds nothing worth persisting (no checked facts, no decisions, no reusable
commands), do not write filler to the vault. Say so in one line, then suggest `scout`:
the session may be thin because the question deserves real research. Name the topic the
session circled around, so the user can run `/scout <topic>` directly.

## Step 2 — Map each finding to its proper place

1. Locate the vault. Prefer the `obsidian` CLI (`obsidian vault` / default vault). Fall back to the vault path from the user's global agent instructions, then to asking the user.
2. Read the vault's own conventions first: its README/index notes and the user's global agent instructions (journal layout, frontmatter rules, tag rules such as `llm-generated`, wikilink style).
3. Search before creating: `rg -il "<keywords>"` over the vault. Reuse an existing topic, area, or resource note that covers the subject. Create a new note only when nothing fits.
4. Session journals (timestamped session logs) follow the vault's journal convention and live only where that convention puts them. Topic knowledge goes to the topic's own note, not only to the journal.
5. Prefer the vault's areas folder (e.g. `03 areas/`, matching the vault's numbered layout)
   as the default home for durable knowledge. Deviate when a finding clearly belongs
   elsewhere: a dated session log goes to the journal folder, pure reference material can
   go to resources, and the vault's own conventions win when they say otherwise. When unsure
   where a finding belongs, pick the best location and note the uncertainty in the report.
6. Long-form reports (scout research, deep dives) have their own home when the vault has a
   `98 agents/` directory: `98 agents/reports/YYYY-MM/`, named `YYYY-MM-DD HHMM - <slug>.md`
   like session notes. If the session produced a report that exists only outside the vault,
   copy it there with the vault's required frontmatter. Do not inline report content
   into topic notes — link the report instead.

## Step 3 — Write the changes

For each finding:

- Apply edits with the Edit tool (exact-match replacements) and create new notes with Write.
- New notes need frontmatter per vault convention (including the vault's required tags) and
  wikilinks to related notes.
- Follow the vault's note templates field by field, for new notes and for edits to existing
  ones. Use only the fields the template defines; never add a field the vault does not use.
  With no template for the note type, copy the structure of the closest existing notes in
  the same folder. Typical fields, when the template has them:
  - Facts carry their own source and checked date (e.g. `- Fact. Source: <link>. Checked
    [[YYYY-MM-DD]].`). Write every new or fixed fact that way.
  - A verification date (e.g. `verified_at`) moves only when this session checked the
    note's facts against their sources. Writing a fact is not verifying the note.
  - A one-line `description:`, when the template has one, on a new note whose name alone
    does not say what it is.
- Keep each insert concise and atomic: one idea per bullet, no session narrative in topic notes.
- When a finding contradicts an existing claim, do not append it next to the old one. Check
  both against the source (file, command, system). If the new finding holds, fix the old
  claim in place and give it the new source and checked date; keep the reason in the
  session journal, not in the note. If the sources disagree and you cannot settle it, keep
  both claims, mark the conflict on the line, and list it in the report as an open question.
  Never resolve a contradiction in a note marked as human-written by rewording it; flag it.
- No secrets, tokens, or pasted logs.
- Add or update backlinks: link the journal session from topic notes and vice versa, per vault
  convention. Link any vault report copy (see Step 2) from the topic notes it belongs to.

Then fan out. A finding rarely concerns one note. After the primary edits, find the notes
that the findings touch (`rg -il` on the systems, people, repos, and terms involved) and
update them where a reader would miss the change:

- Cross-link a new or changed topic note with the area or resource note on the same system,
  in both directions.
- Link a person note (e.g. `04 people/`) when the session found who owns, decides, or
  blocks something; add the fact to the person note when it is durable.
- Fix a claim in another note that a finding makes stale (same rule as contradictions above).

In notes the agent did not write, add links and fix verified facts only: smallest edit, no
rewording of human prose. Do not fan out into notes that merely mention a term in passing.

## Step 4 — Report

- Report the paths touched and a one-line summary of each change. When the terminal supports it,
  render vault paths as clickable `obsidian://open?path=` links.
- List each contradiction found: the note, the old claim, the new claim, and whether it was
  fixed or left open.
