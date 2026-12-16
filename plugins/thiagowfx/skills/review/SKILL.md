---
name: review
description: Comprehensive, high-signal code review of a pull request or local diff — value first, then design, security, privacy, ergonomics, best practices, consistency, tests, and verification. Pushes back hard when a change adds no value. Reports only findings that matter, skips nitpicks, but is strict on verification evidence and formal methods. Static judgment of the diff — to prove the change works by running it (before/after, attacks, chaos, UI), use verify. Use whenever the user says "/review", "review this PR", "review my changes", "code review", "what's wrong with this PR", "is this ready to merge", "check this diff", or pastes a PR URL and asks for feedback.
argument-hint: "[PR number or URL]"
---

Review this change: $ARGUMENTS

Produce few, relevant, verified findings. Silence is a valid result. A review that lists ten trivial
items hides the one that matters.

## 1. Resolve the target

- Argument is a PR number or URL: use that PR.
- No argument: use the current branch's PR (`gh pr view`).
- No PR: review the local diff against the default branch (`git diff origin/HEAD...` plus
  uncommitted changes). Say which one you reviewed.

## 2. Gather context

Collect in parallel where possible:

- `gh pr view <pr> --json number,title,body,author,baseRefName,headRefName,files,statusCheckRollup,reviews,comments`
- `gh pr diff <pr>`
- Existing review threads (GraphQL `reviewThreads`, as in the `catchup` skill). Do not repeat a
  point that a reviewer already raised, unless the author dismissed it wrongly.
- Linked issues or tickets in the PR body: read them for the intent of the change.
- Repo conventions: `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, linter and formatter configs.

Read beyond the diff. For each changed symbol, read the full file, its callers, its tests, and
one or two sibling implementations. Most real defects sit at the boundary between changed and
unchanged code. A large or generated diff (lockfiles, vendored code, snapshots): skim it, and say so.

## 3. Value: answer this before anything else

Does the change add value? State the value in one sentence. If you cannot, that is the review.

**The value test:** the change must make something better for a user, an operator, or a future
reader — a fix, a feature, a removal of a real risk, a cost reduction, a readability gain with a
named beneficiary. "Cleaner", "more consistent", or "best practice" without a concrete beneficiary
does not pass.

**Changes that fail the test:**

- Pure churn: renames, moves, or reformats with no readability or behavior gain.
- Refactors with no stated goal, or speculative abstractions for one caller.
- Code added "for later", "just in case", or because a tool suggested it.
- Duplication added where a call to the existing code works.
- Changes that undo and redo the same thing across files (A to B, B to A style).
- No-op diffs: the merged result equals the base, or the change only touches dead code.

**When the value is missing, push back hard.** Do not soften it with praise. A no-value PR still
costs review time, CI time, and maintenance surface. Say so. Recommend that the author close the PR
or restate it around the actual problem. Then stop: do not run the full lens review on a change
that should not merge. Move to the output with the verdict "No value".

**Low value is not no value.** A typo fix or a one-line comment correction has small but real
value. Note it under Low value and keep the review proportionate: do not spend ten findings on a
one-line change.

## 4. Review lenses

Apply each lens. Skip a lens that does not apply. Do not pad.

- **Design**: does the change solve the stated problem at the right layer? Look for wrong
  abstractions, leaky interfaces, hidden coupling, duplicated logic, a simpler design that the
  author missed, and behavior changes that the PR body does not mention.
- **Correctness**: edge cases, error paths, concurrency and ordering, resource leaks, off-by-one,
  null or empty input, idempotency, backward compatibility of APIs, data, and config.
- **Security**: injection, authn and authz gaps, secrets in code or logs, unsafe deserialization,
  path traversal, SSRF, weak crypto, overly broad permissions, new dependencies (provenance,
  pinning, maintenance). Findings here are static readings: a plausible exploit that needs a
  reproduction is a hypothesis — label it as one and hand it to `/verify`.
- **Privacy**: personal data in logs, metrics, errors, or analytics; data retention; new data
  flows to third parties; identifiers that let someone correlate users.
- **Ergonomics**: API and CLI shape, misleading names, error messages without clear recovery
  steps, unexpected defaults, and config that is easy to get wrong.
- **Best practices**: idioms of the language and framework, documented upstream guidance. Cite the
  docs when you rely on them.
- **Consistency**: does the change follow the patterns already in the repo (structure, naming,
  error handling, logging, test layout)? A new pattern needs a reason. Point to the precedent.
- **Tests**: does each behavior change have a test that fails without the change? Are failure
  paths tested, not only the happy path? Are tests deterministic (no sleeps, real clocks,
  network, order dependence)? Do assertions check behavior, not implementation details? Flag
  deleted or weakened tests and new skips. If the repo has a test precedent and the PR adds no
  test, that is a finding.

## 5. Verification: be strict here

This is the one area where small gaps count. Report each gap, even a minor one.

This section audits evidence; it does not execute the change. The only execution allowed in a
review is §6's cheap local checks, and only to confirm a finding. When evidence is missing or
doubted, name the gap and suggest `/verify`; do not run end-to-end checks here.

**Evidence in the PR:**

- The PR body has a Verification section. Each claim maps to a command or step and a result.
- The evidence was produced on the final code, not an earlier revision.
- CI ran the relevant tests. Confirm in `statusCheckRollup` that they ran and were not skipped,
  neutral, or filtered out. A green check that did not exercise the change is not evidence.
- Claims such as "tested", "works", or "no impact" without proof are findings.
- The steps are reproducible by a reviewer: exact commands, environment, and expected output.
- Rollout and rollback are verifiable for risky changes (flags, migrations, infra).

**Formal methods, where present** (proofs, specs, model checks, property tests, refinement types,
contracts, static analyzers) — audit the artifacts only:

- No unexplained holes: `sorry`, `admit`, `Admitted`, `assume`, `axiom`, `@ts-ignore`,
  `# type: ignore`, `unsafe`, `nolint`, `@SuppressWarnings`, disabled checks. Each one needs a
  justification.
- Model-checking bounds (state space, depth, number of processes) are stated and match the claim.
  Bounded results are not described as full proofs.
- A change to verified code keeps the proof or check in sync. A stale proof is a finding.

Running the spec, planting a bug to show the check discriminates, and checking model-versus-code
mapping are `/verify`'s job.

## 6. Check each finding before you report it

- Confirm the claim against the code: read the file, `rg` for callers, check the types.
- Run cheap local checks (tests, type checker, linter) only to confirm or kill a specific
  finding, when the checkout is the user's own code — never to prove the change works; that is
  `/verify`. Do not execute code from a PR by an untrusted author. Never run anything against
  production.
- If you cannot confirm a finding, drop it or label it as a question.

## 7. Filter: what not to report

- Formatting, import order, and style issues that a linter or formatter catches.
- Personal preferences in naming or structure when the code is clear and consistent with the repo.
- Hypothetical problems with no plausible path to happen.
- Praise, and walkthroughs of what the diff does. The author knows. (The one-line Value statement
  in the executive summary is the exception: it shows what you understood.)
- Out-of-scope refactors. Mention a pre-existing bug only if the change makes it worse or it is
  severe.

When in doubt, leave it out — except for verification (section 5).

## 8. Output

Use this structure. Omit an empty section, except the executive summary and scope.

```markdown
## Executive summary

**Verdict:** Ready | Ready after fixes | Needs rework | No value — main reason in one clause.

- **Value:** what the change adds, in one sentence, or "None — recommend close" if it adds nothing.
- **Top issues:** the 1-3 findings that drive the verdict, one line each. "None" if none.
- **Verification:** Sufficient | Partial | Missing — one clause why.
- **Counts:** N blocker, N should fix, N verification.

## Blockers

## Should fix

## Verification

## Low value

## Scope
```

Keep the executive summary to six lines or fewer. A reader who stops there must know whether to
merge and what to fix first.

Severities:

- **Blocker**: defect, security or privacy issue, data loss, broken contract, or a claim with no
  verification.
- **Should fix**: real risk or clear deviation from repo practice, not an immediate defect.
- **Verification**: gaps from section 5, any size.

In each section, order findings by impact. Number them across sections (1, 2, 3, ...) so the user
can refer to them, for example "fix 2 and 4". Each finding:

```text
1. path/to/file.ext:LINE — one-line title
   Why: concrete impact (what breaks, for whom, when).
   Fix: specific change, or a short code suggestion.
```

Scope: one or two lines on what you did not review and why (for example, generated files, or a
check that you could not run).

If the verdict is No value, the executive summary and scope are the whole review. List the failed
value claims as the findings, recommend close or restate, and stop.

If there are no findings, write the executive summary (counts all zero) and the scope only. Do not
invent findings to fill the sections.

## 9. Post on request only

Do not post to GitHub unless the user asks. When asked, create one **pending** review with inline
comments (`gh api repos/{owner}/{repo}/pulls/{number}/reviews` with `comments[]`, no `event`), so the
user can edit and submit it. Never approve or request changes on the user's behalf. Do not post on
a PR the user does not own without explicit confirmation.

## 10. Next step

Suggest by name; do not run the next skill yourself.

- Verification evidence Missing or Partial: suggest `/verify` on the same target.
- Blockers found: suggest `/solve` to fix them.
- Verdict Ready but the user still wants behavioral proof: suggest `/verify`.
