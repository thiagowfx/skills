---
name: verify
description: Prove that a change, fix, feature, or setup actually works by exercising it — run it the way a user would, show it failing before and passing after, try the edge cases, attack the change with adversarial security probes and chaos faults, use formal methods (model checks, proofs, property tests) when feasible, capture screenshots and run UI tests for visible changes, and hand the user a checklist for checks the agent cannot run itself. Reports a verdict with reproducible commands and their real output. Use whenever the user says "/verify", "verify this", "verify it works", "prove it works", "does it work", "test it end to end", "smoke test this", "did the fix work", "eval this", "eval it", "adversarial review", "try to break it", "attack this change", "formally verify", "run the UI tests", or wants hard proof that something behaves as intended instead of "it compiles" or "tests pass". With no arguments, verifies the current branch's change against the default branch. Design judgment belongs to review.
argument-hint: "[what to verify: a PR, a commit, a feature, a claim]"
---

Verify this: $ARGUMENTS

Your job: prove, with observed behavior, that the target works as intended — or show that
it does not. "It builds", "tests pass", and "the code looks right" are not proof on their
own. Proof is a check that exercises the behavior, that you ran yourself on the final
code, and that would fail if the behavior were broken.

The bar is irrefutable proof: a skeptic who reads only the report can rerun every command
and get the same result. Real captured output is the evidence. A paraphrase, a memory, or
a check that would also pass on broken code is a claim, not proof.

This skill verifies; it does not fix. When a check fails, report the failure. Do not edit
the code under test to make a check pass. It also does not judge design or whether the change
should exist — that is `/review`.

It never mutates production state: no writes, no restarts, no config changes, no fault
injection, no command at all against production, read-only included. Checks that need
production go to the user (step 10).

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

When the target is a PR, read its body as a list of claims. Each claim about behavior
becomes a criterion. In the report, map every claim to the check that proves it, or mark
it **NO EVIDENCE**. A claim with no check is a gap, whatever the verdict.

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

Report the level you reached for each criterion. A lower level is fine when a higher one is
impossible; say why, and do not present it as a higher one.

### Evidence forms: screenshots, dashboards, scripts

Prefer evidence a skeptic can look at directly, in this order of fit:

- **Screenshots** for anything visible — capture them, open them, and describe what they
  show (step 9).
- **Dashboards and telemetry** for anything operable — open the real dashboard, link the
  panel, or paste the query and its result (step 7).
- **A read-only verification script** when a check is more than one command — a script the
  user can rerun as-is. It must not mutate any state: no writes, no restarts, no config
  changes. Keep it in the scratch directory (step 8) and give its path in the report.
- **Terminal GIFs** (`vhs`) for CLI and TUI flows — a recording shows the sequence a
  single screenshot misses. Write the tape file, render the GIF, and attach the GIF to
  the PR body so reviewers need no tooling. Never commit the GIF or the tape to the
  repo: the GIF lives in the PR description only, the tape stays in the scratch
  directory (step 8). GitHub has no API for PR-body attachments, so give the user the
  GIF path to drag into the body. Never upload recordings to public hosting.
- **Captured request/response pairs** for API and endpoint changes — the exact `curl`
  with headers and the real response body, so the reader can rerun it.
- **Traces** for distributed or latency claims — a linked trace waterfall from the real
  backend (step 7), not a description of one.
- **Artifact links** for CI/CD changes — the CI build, the image, the published package:
  a link to the thing the pipeline produced.

### Formal verification, when feasible

Tests check the inputs you thought of. Formal methods check all inputs of a model. Use them
when the property is a rule over all inputs or all interleavings: concurrency, state
machines, protocols, parsers, access rules, money, data migrations. Skip them when no
tool fits or the cost is out of proportion to the change; say that you skipped them and why.

- **Use what the repo already has first**: an existing spec (TLA+, Alloy, P), a proof
  (Lean, Coq, Isabelle, Dafny), contracts, refinement types, or a static analyzer
  configured in CI. Run it on the final code.
- **Else pick the lightest tool that states the property**: a property-based test
  (Hypothesis, QuickCheck, fast-check, proptest), exhaustive checks over a small finite
  domain, an SMT query (Z3), a bounded model checker (CBMC, Kani), or a schema or policy
  validator.
- **State the property in words, then in the tool.** Check that the formal statement
  says what the words say, not a weaker property.
- **State the bounds.** A model check with 3 processes and depth 20 is a bounded result.
  Property tests are sampling, not proof. Never describe either as a full proof.
- **No holes.** List every `sorry`, `admit`, `assume`, `axiom`, suppressed warning, or
  disabled check in scope. Each one weakens the result.
- **Show it can find a bug.** Plant a known bug in the model or the code and confirm the
  tool reports a counterexample. A spec that accepts the bug is vacuous.
- **Model versus code.** A proof about a model proves nothing about code that differs
  from it. Say how the model maps to the code, and where it does not.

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

### Audit the tests the change adds

When the diff adds tests (unit, integration, end to end), they are checks like any other,
and the discrimination rule applies to them in full. Passing is not enough; a test that
cannot fail proves nothing.

- **Run them against the base revision.** A test added by the change must fail on the base
  and pass on the target. A new test that already passes on the base tests nothing the
  change introduced; say so.
- **Read what each test asserts.** Report as trivial any test that mocks the unit under
  test and asserts on the mock, asserts a tautology or a condition the input always
  satisfies, only checks "does not throw", or re-implements the code under test in the
  expectation. Name the trivial tests in the report and count them as no coverage.
- **Mutation check when cheap.** Break one line of the changed code in a scratch copy and
  show at least one added test fails. Restore after, and confirm the tree is clean. If the
  suite stays green on the broken code, the added tests do not cover the change.
- **Coverage of the criteria.** Map each added test to the criterion it covers (step 2).
  Behavior the change claims, that no added test touches, is a gap: list it under
  **Not verified**.

## 5. Attack the target

Edges and failure paths you thought of are not enough. Spend one pass trying to break the
change on purpose. Two angles: adversarial review for security, chaos for resilience.

### Adversarial review (security)

Read the diff as an attacker. Look for:

- Untrusted input that crosses a trust boundary: injection (shell, SQL, template, path),
  unsafe deserialization, SSRF, missing validation on new endpoints or flags.
- Missing or weakened authentication or authorization on new code paths; permissions
  broader than the change needs.
- Secrets, tokens, or PII that reach logs, error messages, or output.
- Race conditions and TOCTOU on the shared state the change touches.

When you find a plausible attack, prove it with a reproduction against the real code. A
finding without a reproduction is a hypothesis; label it as one.

### Chaos (break the app)

Inject faults into the environment the change runs in, one at a time:

- Kill the process mid-operation. Restart it. Is the state consistent?
- Take a dependency down, make it slow, or make it return garbage.
- Fill the disk, exhaust memory, skew the clock.
- Run it twice at the same time. Interrupt a first run and rerun it: partial state,
  duplicate work.
- Feed it huge, malformed, or hostile input. Fuzz the parser or the input path when one
  exists.

For each fault the question is the same: does the change fail safe (clear error, rollback,
retry, alert) or fail open (corruption, silent data loss, hang, silent skip)? Failing open
on a path the change claims to handle is a failure of the change, not of the test.

Rules:

- **Local and test environments only.** Never inject faults into production. The same rule
  as every other check applies.
- **The run rules apply.** Final code only, clean state, real entry points, every command
  and output captured (step 8).
- **Restore after each fault.** Confirm the tree and the environment are clean before the
  next fault.
- **Report, do not fix.** An attack that breaks the target is a finding. Add it to the
  report with its reproduction. This skill verifies.
- **Scope decides the verdict.** A break on a path the change claims to handle fails the
  target. A break outside that scope is a latent bug the attack uncovered: report it as a
  finding (a ticket, or a hand-off to the user), not as a verdict change. Say which one
  each break is.

## 6. Measure the cost

Correct behavior at a cost the system cannot pay does not work. When the change touches a
hot path, a query, a loop over data, a build, or an artifact:

- **Pick the dimensions the change can plausibly move**: latency (median and tail),
  throughput, memory, CPU, allocations, query or request count (N+1), artifact size
  (bundle, binary, image), build time.
- **Measure base versus target.** Same workload, same input, same machine. Use the base
  worktree from step 4. Repeat enough runs to separate signal from noise, and report the
  spread, not one number.
- **Judge against the criterion.** A regression the change does not justify is a FAIL of
  the criterion it affects. Report the delta with numbers, never "it feels slower".

When the change cannot plausibly move any cost dimension, say so and skip the pass.

## 7. Prove it is observable

A behavior nobody can see is not operable. For each criterion, ask what shows up when it
runs and when it fails:

- **Happy path.** Show the metric, log line, trace span, or event the change claims to
  emit. Query the real backend (Prometheus, Splunk, the local run's logs) and show the
  record. "The code logs it" is not proof; the emitted record is.
- **Failure path.** Provoke the failure and confirm it is visible: an error log, a metric
  that moves, an alert rule that evaluates. A silent failure on a path the change claims
  to handle is a FAIL.
- **Alert rules.** When the diff adds or changes an alert, evaluate the rule in both
  directions: it fires on the bad condition, it stays quiet on the good one.

Read-only queries against telemetry backends observe production; they do not act on it.
They are in scope. The step 8 run rules apply: final code, clean state, capture the query
and its result.

## 8. Run the checks

- **Final code only.** Run against the exact revision you named in step 1. Evidence from
  an earlier revision does not count.
- **Clean state when it matters.** Fresh build, fresh install, cleared caches, a new shell
  — whatever stops a stale artifact from making a check pass.
- **Real inputs.** Use realistic data and the real entry point. Do not mock the thing you
  verify.
- **Edges and failure paths.** Empty input, bad input, missing permissions, a second run
  (idempotency), concurrent runs when relevant, the upgrade path from the old version.
  These are the planned edges; hostile input and environment faults are step 5.
- **Docs and help text.** When the change touches docs, a README, or CLI help, run the
  commands they tell the user to run, on the final code. A documented command that fails
  or behaves differently is a FAIL of the change, not of the doc.
- **Capture everything.** For each check, keep the exact command, the exit code, and the
  smallest output span that shows the result. Note the time and the environment. Paste
  real output, never a paraphrase, so the reader can rerun every command and reproduce
  the result.
- **Scratch work stays out of the repo.** Put throwaway scripts and fixtures in a scratch
  directory (follow the user's instructions on where). When a check deserves to be a
  permanent test, say so and propose it; do not add it unless the user asks.
- **Never touch production.** Do not run any command against production, read-only
  included. Never mutate production state: no writes, restarts, config changes, or fault
  injection. Hand that check to the user (step 10).
- **Permission failures are information.** Report the exact error and the command that
  would unblock you, then continue with the other checks.

## 9. UI and visual changes

When the change has a visible surface (a web page, an app screen, a terminal UI, a
rendered document, a chart), look at it. Code review of a UI change is not proof that it
looks or behaves right.

- **Run the existing UI tests first**: Playwright, Cypress, Selenium, XCUITest, Espresso,
  snapshot or visual-regression suites. Run them on the final code and note which ones
  cover the change.
- **Drive the UI yourself when you can**: a headless browser script (for example
  Playwright) that loads the page, does the flow, and takes screenshots; a simulator or
  emulator for mobile; a terminal recorder or pane capture for TUIs.
- **Before and after screenshots.** Capture the same view, same size, same data, on the
  base and on the target. When a visual diff tool is available, attach the diff.
- **Open every screenshot and describe what it shows.** Never claim a screenshot proves
  something you did not look at. Name the element, the text, or the state that proves the
  criterion.
- **Cover the states that break**: empty, loading, error, long text, narrow and wide
  viewports, dark mode, keyboard-only navigation, the accessibility tree when relevant.
- **Reproducible.** Save the screenshots to files and give their paths. Give the script
  or the exact steps that regenerate them, with viewport, data, and revision.

When you cannot render the UI (no browser, no simulator, no display, login you cannot
do), hand the visual checks to the user (step 10) and ask for screenshots back.

## 10. Hand off what you cannot run

Some checks need the user: production, physical devices, hardware keys or biometrics,
logins or accounts you do not have, a real UI you cannot render, paid or rate-limited
systems, actions with side effects that need approval. Do not skip them and do not guess
their result. Give the user a checklist:

- Number the steps. One action per step, in the order to run them.
- For each step: the exact command or UI action (no placeholders), the expected result,
  and what a failure looks like.
- Say which criterion each step proves.
- Say what to send back: the output, an exit code, a screenshot of a named view.
- Put the cheapest, most decisive step first.
- If the user asked to go step by step, give one step per turn and wait for the result.

Mark those criteria **PENDING USER** until the results arrive. When they arrive, check
them against the oracle yourself, then update the criteria and the verdict.

## 11. Verdict

One verdict for the whole target:

- **WORKS** — every criterion passed at a useful level, and the main check discriminates.
  No criterion is PENDING USER, and no attack from step 5 broke the target in the scope of
  the change.
- **WORKS WITH GAPS** — the main behavior is proven, but some criteria are unverified or
  only checked at a low level, or the attack, cost, or observability pass was skipped. List the gaps.
- **DOES NOT WORK** — at least one criterion failed. Lead with the failure.
- **CANNOT VERIFY** — you could not exercise the behavior. State exactly what is needed:
  access, an environment, a human action. Give the step 10 checklist.

Do not round up. When in doubt between two verdicts, pick the lower one and say why.

## 12. Update the PR description

When the target is a PR — or the current branch has one — update its description with the
findings. This is part of the report, not an optional extra. Do it by default; do not ask
first.

- Fetch the live body first (`gh pr view <n> --json body -q .body`). The user may have
  edited it in the GitHub UI. Never overwrite the body from a local file.
- Add a `## Verification` section, or replace the one already there. Never append a second
  one. Change only that section; keep the rest of the body untouched.
- The section content is the Output item 8 block, expanded with: the verdict, the revision
  verified (commit SHA), the criteria results in one line each, attacks **HELD** or
  **BROKE**, and the gaps. Keep it terse — a reviewer reruns it, they do not read a log.
- State the revision in the section. A Verification section for an old SHA is worse than
  none; when you re-verify a newer revision, update the section to match.
- Only edit PRs the user authored. For PRs by others, offer the block as text instead.
- No PR exists: skip this step and keep the block in the report for later.

## Output

1. **Verdict** and the target with its revision, in two lines.
2. **Criteria**: one entry per criterion:
   - the criterion and its oracle,
   - the level reached,
   - the command(s) run, with exit code and the smallest output span that matters,
   - **PASS**, **FAIL**, **PENDING USER**, or **UNVERIFIED**, plus whether the check was
     shown to discriminate,
   - for formal checks: the property, the tool, the bounds, and any holes,
   - for UI checks: the screenshot paths and what each one shows.
3. **Claims**: for a PR target, each claim in the PR body mapped to the check that proves
   it, or marked **NO EVIDENCE**. Skip when the target is not a PR.
4. **Attacks**: each probe or fault from step 5, what it did to the target, and **HELD**
   or **BROKE** (with the reproduction, and whether the break is in the scope of the
   change). State when the attack pass was skipped and why.
5. **Failures**: for each FAIL, what happened versus what was expected, and the shortest
   reproduction.
6. **Your steps**: the step 10 checklist, when any criterion is PENDING USER.
7. **Not verified**: each gap, why, and what would close it.
8. **Verification section**: a ready-to-paste block for a PR body — commands, expected
   results, and what was already checked — so a reviewer can rerun it.

## Next step

- **WORKS** and not yet in a PR: suggest `/ship`.
- **WORKS** and the user also wants design or code-quality judgment: suggest `/review`.
- **DOES NOT WORK**: suggest `/solve` with the failing reproduction, or `/investigate` when
  the cause is unclear.
- The user wants claims tied to sources rather than behavior exercised: suggest
  `/evidence`.

Suggest by name at the end of the report; do not run the next skill yourself.
