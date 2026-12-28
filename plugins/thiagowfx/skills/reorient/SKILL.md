---
name: reorient
description: Recap the remaining steps of a multi-step plan given earlier in the session, skipping the steps already completed. Use when the user says "/reorient", "reorient", "where were we", "what's left", "recap the remaining steps", "remind me of the instructions", "which step are we on", or wants to resume a step-by-step plan after an interruption without replaying finished steps.
---

Recap the remaining instructions of an in-progress multi-step plan. Read-only: do not
execute any step, do not start the next one.

## Workflow

1. **Find the plan.** Look back through the session for the most recent numbered or
   ordered list of instructions the assistant gave (a plan, a runbook, migration steps,
   a "Your move" list). If several plans exist, use the most recent unfinished one. If
   none exists, say so in one line and stop.
2. **Mark completed steps.** From the session history, decide which steps are done.
   Signals: the user said "done" / "ok" / "next", a command or tool call for the step
   ran and its success check passed, or a later step already started. Do not guess: if a
   step's status is unclear, mark it as "unclear" instead of done.
3. **Recap.** Output, in this order:
   - One line: where we are, e.g. "Step 2 of 5 done. 3 steps remain."
   - The original plan in full, with each completed step marked (e.g. `~~step~~` or
     `[x]`) and unclear steps flagged.
   - The next step restated in full detail, with its success check, so the user can act
     on it without scrolling up.
   - The steps after that as a compact list (one line each).
4. **Stop.** Wait for the user. Do not proceed with the next step unless asked.

## Rules

- Quote the original instruction wording where possible. Do not silently rewrite or
  re-scope the plan.
- If the plan changed mid-session (a step was replaced or dropped), use the latest
  version and note the change in one line.
- Keep the recap short. The goal is orientation, not a summary of everything done so far.
