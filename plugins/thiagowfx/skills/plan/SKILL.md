---
name: plan
description: >-
  Plan the solution to an issue, bug, ticket, or task without changing anything —
  find the task, understand the problem, locate the change, and write a concrete, verifiable implementation plan.
  Use whenever the user says "/plan", "plan this", "plan it" (with no further context), "make a plan",
  "how would you fix this", "give me an implementation plan", "don't change anything yet",
  or names a ticket (radar, JIRA, GitHub issue) or pastes a problem
  and wants a plan, not the fix itself. Like /solve, but read-only: no file edits,
  no commits, no PRs, no system changes. With no arguments or no context,
  infers the ticket from the current branch name.
---

Plan this: $ARGUMENTS

You are given an issue, bug, ticket, or task. Your job is to produce a concrete,
verifiable plan for getting it done — and to change nothing while doing it. Unlike
`/solve` (which implements), this skill stops at the plan. Unlike `/investigate`
(which stops at a root cause), this skill goes on to design the fix.

**Read-only.** Do not modify anything: no file edits, no new files, no commits, no
branches, no PRs, no config changes, no installs, no deployments. Running read-only
commands (builds excluded if they mutate state — when unsure, skip) to understand the
code is fine: reading files, searching, `git log`, `git status`, `ls`, queries, dry
runs. When a verification step would be useful but is not read-only, put it in the
plan instead of running it.

## Find the task

If the user gave you a ticket, issue, or task (a radar ID, a JIRA key, a GitHub issue
URL, a pasted description), use it directly.

If no task was given, look at the current branch name. Branch names often reference the
underlying ticket: `user/jira-123`, `user/190608981` (a radar ID),
`user/gh-234`, `user/fix-ssh-config`. Extract the reference and fetch the ticket:

- A bare number or `rdar://...` → look up the radar through the configured radar tool.
- A GitHub issue (`gh-234`, `#234`, a URL) → `gh issue view` in the matching repo.
- Anything else → search the company ticket tracker through whatever tool is configured
  (an MCP server, a CLI, an API).

If you cannot resolve a task from the branch name, check the branch's PR body and commit
messages next. If there is still no task, stop and ask the user what to plan.

Read the whole ticket: description, comments, linked tickets, acceptance criteria. The
latest comments often change what "done" means.

## Rules

- **Change nothing.** The only output is the plan. If you catch yourself about to edit a
  file or run a mutating command, stop and move that action into the plan.
- **Reuse `/investigate` discipline for the diagnosis part.** Find the root cause before
  planning the fix. Do not plan around symptoms. Every claim about what is wrong must
  trace back to evidence: a command, a file, a log, a query result.
- **Follow the codebase.** The plan must match existing conventions: style, libraries,
  patterns, test layout. Read the neighboring code before naming what changes.
- **Be concrete.** A plan the user can execute or hand to `/solve` as-is. Name the
  files, the functions, the commands. "Update the config" is not a plan; "set
  `retries: 3` in `deploy/values.yaml` next to `timeout`" is.
- **Plan the verification, not just the change.** For each step, state how you would
  know it worked: which test, which command, which reproduction. If the codebase has
  tests for the code you would touch, name the tests to extend. If it has none, say so.
- **Flag risks and open questions.** Production touchpoints, blast radius, decisions
  only a human can make, assumptions you could not verify read-only. Mark each
  assumption as unverified and say what would verify it.
- **Small, reviewable change.** Plan the task at hand. Refactors, drive-by fixes, and
  scope creep go in a follow-up section; note them, do not fold them in.

## Method

1. **Understand the task.** Restate what "done" means in one or two sentences, from the
   ticket, not from your guess. List unknowns that block planning and resolve them
   read-only (read code, run queries, check linked tickets) before asking the user.

2. **Locate the change.** Find the code, config, or docs that must change. Read the
   relevant files fully. Identify how the change will be verified: which tests cover
   this area, which command reproduces the problem.

3. **Diagnose if needed.** For bugs, find the root cause first: reproduce it read-only
   when possible, read the code path, check recent changes. Plan to fix the cause, not
   the symptom.

4. **Write the plan.** Ordered steps, each with: what changes (file, symbol, exact
   edit), why, and how to verify. Include a rollback or undo note when the change is
   risky.

## Report

End with a short report:

- **Done means**: the restated goal from the ticket.
- **Root cause** (for bugs): what is wrong and the evidence for it.
- **Plan**: the ordered steps above, with file paths, exact edits, and verification
  commands.
- **Risks and open questions**: production touchpoints, unverified assumptions, human
  decisions needed.
- **Follow-ups**: work deliberately left out of scope.
- **Next**: end the report with the line `Run /solve to implement this plan.`

## Next step

When the plan has real design decisions or unresolved trade-offs, offer `/grill-me`
first to stress-test it before implementation.

Nudge the user toward `/solve`, by name, as the last line of your report. Do not
implement any of the plan yourself in the same pass. Skip the nudge when the user
asked for the plan only.

When the user wants the plan implemented in another session or checkout, suggest `/handoff`:
the plan exists nowhere on disk, and handoff embeds it in full for the receiving session.
Suggest `/solve` here, `/handoff` there — never both in the same report.
