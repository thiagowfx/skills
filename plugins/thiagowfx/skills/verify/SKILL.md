---
name: verify
description: Prove that a change, fix, feature, or setup actually works by exercising it — run it the way a user would, show it failing before and passing after, try the edge cases, and report a verdict with reproducible commands and their real output. Use whenever the user says "/verify", "verify this", "verify it works", "prove it works", "does it work", "make sure it works", "test it end to end", "smoke test this", "did the fix work", "check that X works", or wants hard proof that something behaves as intended instead of "it compiles" or "tests pass". With no arguments or no context, verifies the current branch's change against the default branch.
argument-hint: "[what to verify: a PR, a commit, a feature, a claim]"
---

Verify this: $ARGUMENTS

Your job: prove, with observed behavior, that the target works as intended — or show that
it does not. "It builds", "tests pass", and "the code looks right" are not proof on their
own. Proof is a check that exercises the behavior, that you ran yourself on the final
code, and that would fail if the behavior were broken.

This skill verifies; it does not fix. When a check fails, report the failure. Do not edit
the code under test to make a check pass.

## 1. Resolve the target

Use the first that applies:

- Argument names a target (a PR, a commit, a feature, a command, a config, a claim such as
  "the cron job now runs hourly"): use it.
- The current session already produced a change or a claim that it works: use it.
- Otherwise use the current branch: its PR (`gh pr view`) when there is one, else the diff
  against the default branch plus uncommitted changes.
- Nothing resolvable: ask the user what to verify.

State the target and the exact revision you verify (commit SHA, plus "with uncommitted
changes" when that applies).

## 2. Define "works" before you run anything

Write the acceptance criteria first, as observable outcomes. Take them from the ticket,
the PR body, the commit message, or the user — not from the implementation. For each
criterion, write the oracle: the exact observation that means pass, and the one that
means fail.

- Good: "`foo --dry-run bar.yaml` exits 0 and prints `3 resources unchanged`."
- Bad: "the dry-run works."

Include the negative cases: what must still fail, be rejected, or stay unchanged. A change
that "works" by accepting everything does not work.

When the intent is ambiguous and the sources do not settle it, ask the user before you
spend effort on checks against a guess.

## 3. Pick the strongest feasible check

For each criterion, climb this ladder as high as is safe and practical:

1. **Static**: it builds, lints, type-checks, the config parses or validates.
2. **Unit**: the existing tests for the touched code run and pass.
3. **Integration**: the component runs against its real dependencies (local or test
   instances).
4. **End to end**: run the actual thing the way a user or caller would — the CLI command,
   the HTTP request, the UI flow, the installed package, the rendered page.
5. **Target environment**: the behavior is observed where it must work (staging, a test
   cluster, a fresh machine, the real shell).

Report the rung you reached for each criterion. A lower rung is fine when a higher one is
impossible; say why, and do not present it as a higher one.

## 4. Prove the check discriminates

A check that passes on broken code proves nothing. For at least the main criterion, show
that the check can fail:

- **Before and after.** Run the check on the base revision (a `git worktree` of the
  default branch, or `git stash`) and show it fails or shows the old behavior. Then run it
  on the target and show it passes.
- **Or break it on purpose.** When the base has no equivalent, revert or break the key
  line in a scratch copy and show the check fails. Restore it after, and confirm the tree
  is clean.

When neither is feasible, state that the check is not shown to discriminate.

## 5. Run the checks

- **Final code only.** Run against the exact revision you named in step 1. Evidence from
  an earlier revision does not count.
- **Clean state when it matters.** Fresh build, fresh install, cleared caches, a new shell
  — whatever stops a stale artifact from making a check pass.
- **Real inputs.** Use realistic data and the real entry point. Do not mock the thing you
  verify.
- **Edges and failure paths.** Empty input, bad input, missing permissions, a second run
  (idempotency), concurrent runs when relevant, the upgrade path from the old version.
- **Capture everything.** For each check, keep the exact command, the exit code, and the
  smallest output span that shows the result. Note the time and the environment.
- **Scratch work stays out of the repo.** Put throwaway scripts and fixtures in a scratch
  directory (follow the user's instructions on where). When a check deserves to be a
  permanent test, say so and propose it; do not add it unless the user asks.
- **Never touch production.** Do not run any command against production, read-only
  included. Print the exact command for the user to run, with the expected output, and
  mark that criterion as pending the user.
- **Permission failures are information.** Report the exact error and the command that
  would unblock you, then continue with the other checks.

## 6. Verdict

One verdict for the whole target:

- **WORKS** — every criterion passed at a useful rung, and the main check discriminates.
- **WORKS WITH GAPS** — the main behavior is proven, but some criteria are unverified or
  only checked at a low rung. List the gaps.
- **DOES NOT WORK** — at least one criterion failed. Lead with the failure.
- **CANNOT VERIFY** — you could not exercise the behavior. State exactly what is needed:
  access, an environment, a human action.

Do not round up. When in doubt between two verdicts, pick the lower one and say why.

## Output

1. **Verdict** and the target with its revision, in two lines.
2. **Criteria**: one entry per criterion:
   - the criterion and its oracle,
   - the rung reached,
   - the command(s) run, with exit code and the smallest output span that matters,
   - **PASS**, **FAIL**, or **UNVERIFIED**, plus whether the check was shown to
     discriminate.
3. **Failures**: for each FAIL, what happened versus what was expected, and the shortest
   reproduction.
4. **Not verified**: each gap, why, and the exact step the user can take to close it.
5. **Verification section**: a ready-to-paste block for a PR body — commands, expected
   results, and what was already checked — so a reviewer can rerun it.

## Next step

- **WORKS** and not yet in a PR: suggest `/ship`. Already in a PR whose body lacks this
  proof: offer the Verification section for the PR body.
- **DOES NOT WORK**: suggest `/solve` with the failing reproduction, or `/investigate` when
  the cause is unclear.
- The user wants claims tied to sources rather than behavior exercised: suggest
  `/evidence`.

Suggest by name at the end of the report; do not run the next skill yourself.
