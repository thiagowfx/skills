---
name: absorb
description: Gather the findings of the current session into the user's Obsidian second brain, each in its proper place. Use when the user says "absorb", "absorb this", "save this to Obsidian", "put this in my second brain", "file these findings", or wants session learnings persisted to notes. Always shows proposed edits for review before touching the vault.
argument-hint: "optional: which findings to absorb (default: all of this session)"
---

Persist what this session learned into the user's Obsidian vault. Knowledge goes to the note where a future reader would look for it — not into a single dump file.

## Prime directive: review before write

Never modify the vault on the first pass. Draft every proposed change, present it, and wait for explicit approval. Only apply edits the user approved. If the user approves a subset, apply only that subset.

## Step 1 — Collect the findings

Extract from the conversation:

- Facts learned and their source (checked: file/command/URL; or from memory).
- Decisions made and why.
- Commands, queries, and workarounds worth reusing.
- Gotchas, conflicts between sources, and open questions.

Skip chit-chat, failed attempts that taught nothing, and anything already recorded in the vault.

## Step 2 — Map each finding to its proper place

1. Locate the vault. Prefer the `obsidian` CLI (`obsidian vault` / default vault). Fall back to the vault path from the user's global agent instructions, then to asking the user.
2. Read the vault's own conventions first: its README/index notes and the user's global agent instructions (journal layout, frontmatter rules, tag rules such as `llm-generated`, wikilink style).
3. Search before creating: `rg -il "<keywords>"` over the vault. Reuse an existing topic, area, or resource note that covers the subject. Create a new note only when nothing fits.
4. Session journals (timestamped session logs) follow the vault's journal convention and live only where that convention puts them. Topic knowledge goes to the topic's own note, not only to the journal.
5. Prefer the vault's areas folder (e.g. `03 areas/`, matching the vault's numbered layout)
   as the default home for durable knowledge. Deviate when a finding clearly belongs
   elsewhere: a dated session log goes to the journal folder, pure reference material can
   go to resources, and the vault's own conventions win when they say otherwise. When unsure
   where a finding belongs, propose a location and flag the uncertainty in the review.
6. Long-form reports (scout research, deep dives) have their own home when the vault has a
   `98 agents/` directory: `98 agents/reports/YYYY-MM/`, named `YYYY-MM-DD HHMM - <slug>.md`
   like session notes. If the session produced a report that exists only outside the vault,
   propose copying it there with the vault's required frontmatter. Do not inline report content
   into topic notes — link the report instead.

## Step 3 — Draft the changes

For each finding, produce one concrete proposal:

- Target file (absolute path), and whether it is an edit or a new note.
- For edits: the section to touch and the exact text to insert or replace.
- For new notes: full content, with frontmatter per vault convention (including the vault's required tags) and wikilinks to related notes.
- Keep each insert concise and atomic: one idea per bullet, no session narrative in topic notes.
- No secrets, tokens, or pasted logs in any proposal.

## Step 4 — Present for review

Show the full plan as a numbered list of diffs/new files, one per finding, each with its target path. Ask the user to approve, adjust, or drop each item. Wait. Do not write anything yet.

## Step 5 — Apply and report

After approval:

- Apply edits with the Edit tool (exact-match replacements) and create new notes with Write.
- Add or update backlinks: link the journal session from topic notes and vice versa, per vault
  convention. Link any vault report copy (see Step 2) from the topic notes it belongs to.
- Report the paths touched. When the terminal supports it, render vault paths as clickable `obsidian://open?path=` links.
