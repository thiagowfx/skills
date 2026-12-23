---
name: dream
description: Weekly consolidation pass over the Obsidian second brain. Reads the agent session notes written since the last dream, absorbs their durable findings into topic, area, resource, and people notes, then consolidates — merges duplicates, fixes contradictions, closes superseded open items, re-verifies stale facts — and writes one dream report. Use when the user says "/dream", "dream", "run a dream", "consolidate the vault", "weekly vault consolidation", or a scheduler starts it. Batch counterpart to absorb (one session, in-session) and obsidianlint (vault health).
argument-hint: "optional: 'batch <run-dir> <id>' or 'consolidate <run-dir>' (set by the pi dream extension)"
disable-model-invocation: true
---

A dream is the offline half of the second brain. `absorb` runs inside one session and sees
only that session. A dream runs once a week over every session since the last dream, so it
does what no single session can: spread findings across sessions, merge duplicates, and fix
contradictions between them.

## Modes

| Argument | Started by | Runs |
| --- | --- | --- |
| none | the user, by hand | Steps 1–5 in this session |
| `batch <run-dir> <id>` | the pi `dream` extension | Step 3 for one batch |
| `consolidate <run-dir>` | the pi `dream` extension, after all batches | Steps 4–5 |

In the two extension modes, `<run-dir>/plan.json` holds the run: `vault`, `agentsDir`,
`since`, `runId`, `report` (the report path, relative to the vault), and `batches` (each
with `id`, `topics`, `notes`; note paths are relative to the vault). Batch results are in
`<run-dir>/logs/<id>.log`.

## Rules for every mode

- **Unattended and autonomous.** Nobody answers questions. Never wait for approval.
  Apply every change, including the ones `obsidianlint` says to "propose, then wait":
  the vault is git-backed, so a wrong call is recoverable with `git`. Record each
  judgment call in the report.
- **One vault.** In the extension modes the vault is `vault` in `plan.json`. Read and write
  only there, even when other instructions name another vault path.
- **No session note.** The dream report is the record of the run. This overrides the
  journal rule in the user's global agent instructions, for this run only.
- **Session notes are immutable logs.** Do not edit their body. Frontmatter fixes that
  `obsidianlint` applies directly are allowed.
- **Write like absorb.** Read the sibling `absorb` skill (`../absorb/SKILL.md`) and follow
  its Step 2 (proper place) and Step 3 (templates, fact format with source and checked date,
  ownership of human notes, contradictions, fan-out). Do not repeat a fact that is already
  in the vault.
- **Local only.** The dream works from what is already on this laptop: the vault, local
  files, and local git clones (`rg`, read, `git log`, `git show`). It never touches the
  network or external services: no `brew`, `gh`, `curl`, `spin`, MCP tools, or web
  fetch and search tools. When a fact needs one of those, mark it unverified and list it
  in the report instead of verifying it.
- File tools only (`rg`, read, edit, write). No git in the vault. No secrets, no pasted logs.

## Step 1 — Locate the vault and the window (manual mode)

1. Locate the vault and read its conventions, as in `absorb` Step 2.
2. The last dream is the newest `<agents>/reports/*/YYYY-MM-DD HHMM - dream.md`. Its name
   holds the start time of that run.
3. The window is every session note modified after that time. With no previous dream, use
   the last 7 days.

## Step 2 — Group into batches (manual mode)

Group the session notes in the window by their `topic:` frontmatter (first wikilink when it
is a list). Notes without a topic form their own group. Pack groups into batches of about 15
notes; never split a group unless it alone is larger.

When the harness offers subagents that return before the session ends, give one batch to
each subagent with the Step 3 instructions. Otherwise run the batches one after the other.

## Step 3 — Absorb a batch

For each topic group in the batch:

1. Read the topic note first; it is the curated summary. Then read each session note's
   Decisions, Outcome, and Open questions sections. Read the whole note, or grep the raw
   session transcript narrowly, only when a detail is missing.
2. Collect what the vault does not hold yet: durable facts about a system (its area or
   resource note), facts about a person (the people folder), decisions (the topic's Key
   decisions), and open items that a later session closed.
3. Write them per `absorb`. Update the topic note: Summary current, closed Open items
   marked done, Sessions list complete and newest first.

Most groups are already up to date, because sessions file their own findings. Then change
nothing and say so in one line.

End with a compact result: per topic, each changed path with one line, each contradiction
(note, old claim, new claim, fixed or open), and each unverified item. In batch mode this
reply is the batch result.

## Step 4 — Consolidate

Scope: the notes the batches changed (from the batch results) plus the topics that had
sessions in the window.

1. Run the `obsidianlint` mechanical checks (`../obsidianlint/lint.py`) over the vault.
2. Apply the `obsidianlint` Step 4 fixes: the direct ones, and the judgment ones too
   (merge duplicates, flip `status`, resolve a contradiction you verified against the
   source).
3. Run the `obsidianlint` judgment checks on the scope: contradictions, superseded claims,
   duplicates, status, missing pages.
4. For scoped topics past `stale_after`, re-verify a fact when the check is cheap and
   read-only (read a file, run a read-only command). List the rest in the report.
5. Consolidate related pages, over every topic (not only the scope). List the topic names
   and mark candidate pairs: names that share a token, two topics that link the same
   sessions, systems, or area, or a topic that duplicates its area note. Read each
   candidate pair and judge: same thing, or distinct. For two notes about the same thing,
   merge them: keep the better-developed note, fold the content of the other into it
   (sessions list, open items, key decisions, facts), repoint the wikilinks, delete the
   folded note, and record the merge in the report.

## Step 5 — Write the report

Write the report at `<agents>/reports/YYYY-MM/YYYY-MM-DD HHMM - dream.md` with the vault's
report template frontmatter. In extension mode the path is `report` in `plan.json`; in
manual mode HHMM is the start time of this run.

The `- dream.md` name marks the last run, so the next dream and the scheduler read it.
Never give another note that suffix. When the run fails before this step, write no report:
the next run then covers the same window again.

Sections:

- **Window** — since when, how many session notes, how many batches.
- **Changes** — table: note, change.
- **Contradictions** — note, old claim, new claim, fixed or open.
- **Judgment calls** — the applied changes a human may want to review first: merges (the
  note kept, the note folded, the links repointed), status flips, contradictions resolved
  without a source check. `git` reverts them.
- **Errors** — failed batches (non-zero exit or an error in the log), notes not processed.
- **Lint** — check, count before, count after.

Reply with the report path and a three-line summary.
