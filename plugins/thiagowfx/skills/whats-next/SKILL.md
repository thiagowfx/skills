---
name: whats-next
description: Pick the next thing worth working on in the current repo — or in the current directory when there is no repo — and do it. Use when the user says "/whats-next", "whats-next", "what should I work on next", "move this repo forward", "pick the next task", "work on the next thing", "take the next PROMPT.md item", or wants one well-justified, forward-looking improvement — not a list of suggestions (that is serendipity), and not refactoring for its own sake. If a PROMPT.md is present, takes the next queue item, one at a time, and removes it once completed.
---

Find one thing to work on in the current repo — or in the current
directory, when it is not inside a repo — and do it. The goal is to move
the work toward its next step: forward-looking, generally useful,
justified. Not refactoring for the sake of refactoring, and not churn
without a clear improvement.

## The bar

Every candidate must pass both tests before any work starts:

- **Boss test**: presented to the user's boss, the work is convincing and
  impactful enough that the boss is pleased time went into it. A new
  capability, a real user pain removed, a workflow unblocked. "Tidier code"
  alone does not pass.
- **Justified**: state in 2–3 sentences why this, why now, grounded in
  something concrete (a queue entry, a bug report, a roadmap, user pain).
  If the justification sounds like "while we're here", drop the candidate.

## Step 1 — PROMPT.md first

Check for a `PROMPT.md` at the repo root, or in the current directory when
there is no repo. It is the user's queue of prompts, questions, and TODOs
for future sessions.

- If it exists, take the next item. One item at a time, never several.
- An entry can reference a past session, e.g. `pi --session <id>`. Resume
  that session for context instead of starting cold.
- Iterate with the user as needed: confirm the reading of the entry when it
  is ambiguous, and check in before large or irreversible changes.
- When the task is completed, remove its entry from `PROMPT.md` in the same
  commit (or the working tree, if the repo does not commit such files).

## Step 2 — No PROMPT.md: find a candidate

In a repo, look for its own forward signals, in rough priority order:

1. A roadmap, backlog, or "next steps" section in the README or docs.
2. Open issues or tickets labeled as planned or high-value.
3. Recent bug reports, review feedback, or user complaints that point at one
   fixable root cause.
4. An obvious missing capability the repo's own docs imply but do not deliver.

In a plain directory, the signals are humbler: a README or notes file with
open questions, a script with a TODO that blocks its use, data or drafts
left mid-processing, an unfinished scaffold. The bar still applies in
full.

Weigh candidates against the bar. Present the top one with its
justification; when several plausible candidates tie, ask the user to pick
rather than guessing.

## Doing the work

- Follow the context's conventions: AGENTS.md, tests, lint, commit style.
  Run the checks the repo provides before committing. Outside a repo there
  is nothing to commit — leave the work verified and say so.
- Verify the improvement is real: tests, a before/after command, a build.
  Impact claimed without evidence does not pass the bar.
- In a repo, commit per its conventions. Never push unless the user asks.

## Rules

- One item at a time. Finish or hand off before touching the next.
- Do not manufacture work. If nothing passes the bar, say so in one line and
  stop — an honest "the repo is in good shape" beats a forced refactor.
- Do not conflict with project instructions (e.g. no new test framework
  where there is no precedent).
