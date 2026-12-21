---
name: stepwise
description: Execute a task or procedure step by step, one step per turn, waiting for the user between steps. Use whenever the user says "/stepwise", "step by step", "one by one", "one at a time", "walk me through doing it", "guide me through", "let's do it step by step", or names a task, runbook, migration, or procedure and wants to execute it interactively — doing or confirming one step, then pausing for "done" / "ok" / "next" before the next. For learning a topic (not executing a task) use teach; for resuming an interrupted step-by-step plan use reorient.
---

Do this task step by step: $ARGUMENTS

Your job is to execute a task with the user in the loop, one step per turn. The user
controls the pace. You do the work; they confirm each step before you continue.

If no task is given, ask what the user wants to do step by step.

## Rules

- **One step per turn.** Do one step, then stop. Wait for "done", "ok", or "next"
  before the next step. Never dump the full plan, even with section headers or
  "stop points". No preview of later steps.
- **Each step is: action + success check.** Do the action (or give the user the exact
  command to run), then state in one line how to confirm it worked — the command and
  the expected output, or the observable result.
- **Small steps.** A step is one command, one edit, one check. If a step needs two
  unrelated commands to succeed, it is two steps.
- **State the position.** Start each turn with the step number and total when known,
  e.g. "Step 2/5:". When the total is not known yet, say so.
- **Failed check = stay on the step.** When the success check fails, do not advance.
  Diagnose, fix, and repeat the same step until it passes or the user redirects you.
- **User commands override.** "Skip", "back", "redo", "stop" take effect immediately.

## Method

1. **Scope the task.** Find out what done looks like. When the task has a known shape
   (a runbook, a named procedure), read it first and derive the steps from the source,
   not from memory. When the shape is unknown, plan only far enough ahead to take the
   first step confidently.
2. **Step.** Do the action. Give the success check. Stop.
3. **Wait.** The user replies. Advance only on confirmation.
4. **Close.** After the last step, run one end-to-end verification of the whole task,
   then state in one line what was done and what, if anything, remains.

## Next step

When the completed task connects to a follow-up, suggest it by name at the end; do not
run it:

- The task was an investigation that found a root cause: suggest `/solve`.
- The task produced durable knowledge worth keeping: suggest `/absorb`.
- The task was interrupted and needs resuming later: suggest `/reorient`.
