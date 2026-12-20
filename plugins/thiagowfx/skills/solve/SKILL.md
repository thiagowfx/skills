---
name: solve
description: Relentlessly solve an issue, bug, ticket, or task end-to-end — find it, understand it, implement the fix, verify it, and land it. Use whenever the user says "/solve", "/implement", "solve this", "solve it" (with no further context), "fix this ticket", "work on this issue", "implement this task", "take care of this bug", or names a ticket (JIRA, Linear, GitHub issue) or pastes a problem and wants it actually done, not just investigated. With no arguments or no context, infers the ticket from the current branch name.
---

Solve this: $ARGUMENTS

You are given an issue, bug, ticket, or task. Your job is to get it done: understand the
problem, implement the change, verify it works, and leave the work ready to land. Unlike
`/investigate` (which stops at a root cause), this skill does not stop until the fix is
implemented and verified — or until you are genuinely blocked. Production changes are
the one exception: always ask the user before applying them.

## Find the task

If the user gave you a ticket, issue, or task (a JIRA key, a GitHub issue URL,
a tracker link, a pasted description), use it directly.

If no task was given, look at the current branch name. Branch names often reference the
underlying ticket: `user/jira-123`, `user/12345` (a numeric tracker ID),
`user/gh-234`, `user/fix-ssh-config`. Extract the reference and fetch the ticket:

- A JIRA-style key (`jira-123`, `ABC-123`) → look it up through the configured JIRA tool.
- A GitHub issue (`gh-234`, `#234`, a URL) → `gh issue view` in the matching repo.
- Anything else (a bare number, a tracker URL) → search the company ticket tracker
  through whatever tool is configured (an MCP server, a CLI, an API).

If you cannot resolve a task from the branch name, check the branch's PR body and commit
messages next. If there is still no task, stop and ask the user what to solve.

Read the whole ticket: description, comments, linked tickets, acceptance criteria. The
latest comments often change what "done" means.

## Rules

- **Bias toward action.** Once the problem is understood, fix it. Do not stop at a
  diagnosis or a recommendation when you can make the change yourself.
- **Reuse `/investigate` discipline for the diagnosis part.** Find the root cause before
  fixing. Do not patch symptoms. Every claim about what is wrong must trace back to
  evidence: a command, a file, a log, a query result.
- **Follow the codebase.** Match existing conventions: style, libraries, patterns,
  test layout. Read the neighboring code before writing yours.
- **Follow existing tests.** If the codebase has tests for the code you touch or for
  similar code, extend them to cover your change and run them. If it has none, do not
  introduce a test setup on your own; mention it and ask.
- **Verify the fix, not just the build.** Compiling and passing tests is the floor.
  When feasible, reproduce the original problem, apply the fix, and show the problem is
  gone: run the failing command, the reproduction script, the relevant test.
- **Small, reviewable change.** Fix the task at hand. Refactors, drive-by fixes, and
  scope creep go in a follow-up; note them, do not fold them in.
- **Ask before any production change.** Do not run any command or make any change that
  touches production — deploys, restarts, rollbacks, config or data changes, merges
  that auto-deploy — without explicit user approval first. Present the exact command or
  change, state its blast radius, and wait for confirmation. Bias toward action stops
  at the production boundary.
- **Respect the environment.** Never run mutating commands against production. Present
  the command to the user instead.
- **Permission failures are information, not dead ends.** When a tool fails on access,
  report the exact error and the exact command the user could run to unblock you, then
  continue with other work in the meantime.

## Method

1. **Understand the task.** Restate what "done" means in one or two sentences, from the
   ticket, not from your guess. List unknowns that block implementation and resolve them
   (read code, run commands, check linked tickets) before asking the user.

   If scoping shows the task is large — spans many files, needs design choices, or has
   unclear acceptance criteria — stop before implementing and nudge the user toward
   `/plan`, by name: `Run /plan first to design this before I implement it.` Skip the
   nudge when the user asked for the fix directly or the change is clearly small.

2. **Locate the change.** Find the code, config, or docs that must change. Read the
   relevant files fully. Identify how the change will be verified: which tests cover
   this area, which command reproduces the problem.

3. **Diagnose if needed.** For bugs, find the root cause first: reproduce it, read the
   code path, check recent changes. Fix the cause, not the symptom.

4. **Implement.** Make the change. Keep commits coherent. Follow the repo's commit
   conventions and any branch naming rules.

5. **Verify.** Run the tests. Run the reproduction and show it now passes. Run the
   repo's linters and formatters. Check the diff yourself before declaring done.

6. **Close the loop.** Update the ticket with what was done (or prepare the update text
   for the user when posting is out of scope). Open a PR or leave the branch ready for
   one, per the user's workflow. State plainly what is verified and what is not.

## Stop only when blocked

If you cannot proceed — you lack access to a system, need credentials, need a decision
only a human can make, or the ticket contradicts itself — stop and ask. State exactly:

- what you are blocked on,
- what you would do next if unblocked,
- what you have done so far and how it is verified.

"Blocked, here is why and here is what I need" is a good outcome. An unverified fix
presented as done is not.

## Report

End with a short report:

- **Done**: what changed, in which files, and why.
- **Verification**: the exact commands run and their results; what proves the task is
  done.
- **Not verified**: anything you could not check, and how the user can check it.
- **Follow-ups**: remaining work, tickets to file or update, and anything deliberately
  left out of scope.

## Next step

- **Fix done and verified**: suggest running `/ship` to commit the change and open a PR.
  Suggest it by name at the end of your report; do not ship it yourself in the same
  pass. Skip the suggestion when the user asked for no PR, or when the change is already
  committed and pushed.
- **Root cause unknown**: when quick diagnosis did not find it, stop implementing and
  suggest running `/investigate` on the problem first, then return here with its
  findings. Skip the suggestion when the blocker is access or a human decision — those
  belong in "Stop only when blocked".
