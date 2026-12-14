---
name: safe
description: Deep go/no-go assessment of whether the current PR, branch, or local change is safe to merge — downtime risk, alert and page noise, blast radius, rollback, and whether it is secretly a no-op. Use whenever the user says "/safe", "is this safe to merge", "safe to ship", "will this cause downtime", "will this page anyone", "will this trigger alerts", "will this break prod", "is this a no-op", "go or no-go", "can I merge this", or wants a risk call before merging or deploying. With no arguments or no context, assesses the current branch's PR, falling back to the local diff against the default branch.
argument-hint: "[PR number or URL]"
---

Assess this change: $ARGUMENTS

Produce one recommendation: **GO**, **GO WITH CONDITIONS**, or **NO-GO**. Answer the four
questions the user always asks: will it cause downtime, will it emit alerts or pages, will it
cause trouble, and is it a no-op. The skill recommends; the user decides and merges. Never run
`gh pr merge` or deploy anything. Never run commands against production, not even read-only
ones; print the exact command for the user to run by hand.

## 1. Resolve the target

Use the first that applies:

- Argument is a PR number or URL: use that PR.
- The current session already names a change (a PR, a branch, a diff under discussion): use it.
- Otherwise use the current branch's PR (`gh pr view`).
- No PR: assess the local diff against the default branch (`git diff origin/HEAD...` plus
  uncommitted changes).
- Nothing resolvable: ask the user what to assess.

Always state which target you assessed.

## 2. Gather context

Collect in parallel where possible:

- `gh pr view <pr> --json number,title,body,author,baseRefName,headRefName,files,statusCheckRollup,reviews,comments`
- `gh pr diff <pr>`
- PR body: intent, verification evidence, stated rollout and rollback plan. Missing rollout or
  rollback sections on a risky change is itself a finding.
- Linked issues or tickets: read them for intent.
- Repo conventions: `AGENTS.md`, `CLAUDE.md`, deploy docs, runbooks, freeze policies.
- CI state from `statusCheckRollup`. Not green means not safe; confirm the relevant tests ran
  and were not skipped, neutral, or filtered out.
- Review state: unresolved `CHANGES_REQUESTED` or unanswered reviewer questions count against GO.

Read beyond the diff: for each changed symbol, read its callers, its config, its deploy path.
Risk sits at the boundary between changed and unchanged code.

## 3. Classify the change surface

Tag every touched area. The tag drives how deep each lens goes.

- **Exercised code**: reachable in production today.
- **Gated code**: behind a flag, config key, or dead path — candidate no-op.
- **Config**: flags, limits, thresholds, timeouts, retry counts.
- **Data**: schema changes, migrations, backfills, data format changes.
- **Infra**: deploy definitions, scaling, networking, IAM, dependencies.
- **Observability**: alerts, dashboards, metrics, log lines.
- **Docs / tests / generated**: near-no-op; verify generated output is in sync and checked in.

## 4. Assessment lenses

Apply each lens. Skip a lens that does not apply. Do not pad.

### Downtime

- Version skew: can old and new code run side by side during a rolling deploy (N and N+1)?
  Breaking API, schema, protocol, or message-format changes need an expand-contract or two-phase
  rollout; a one-shot breaking change is a NO-GO unless proven safe.
- Migrations: online-safe (additive, no locks on hot tables, backfill separate)? Destructive
  changes (drop column, drop table, rename) need expand-contract over multiple deploys.
- Rollout transients: restarts, connection storms, cache stampedes, cold-start latency,
  rescheduling of stateful workloads.
- Capacity: new load (QPS, queries, storage, memory) sized and load-tested?
- Dependencies: new downstream calls without timeout, retry budget, or fallback; coordinated
  multi-service changes that must deploy in a specific order.

### Alerts and pages

- Rollout itself: will the deploy trip error-rate, restart, crashloop, latency, or
  replica-count alerts? If yes, that must be expected and documented, not a surprise page.
- New alerts: thresholds sane, tested, routed to the right channel, not paging on noise.
- Renamed or removed metrics, labels, or dashboards: existing alerts silently stop matching. A
  renamed metric is an invisible outage of monitoring.
- New `error`- or `warn`-level log lines on hot paths: log spam becomes alert noise and cost.
- Removed alerts or silences: name who watches that failure mode now.

### Behavioral change vs no-op

- Is the changed code reachable in production? Flag off, dead code, an unused config key, a
  test-only path — verify the reachability claim against the code, do not trust the PR body.
- PR claims "no-op" or "pure refactor": the diff must show no behavioral change. Run the tests.
- PR claims a fix or feature but the assessment shows the path is unreachable: that mismatch is
  a finding — either the PR is wrong about what it does, or the change does nothing.

### Rollback and blast radius

- Reversible by revert and redeploy, or does it leave persistent state (data written, schema
  changed, messages consumed, caches poisoned)? Irreversible changes raise the bar to
  GO WITH CONDITIONS at best.
- Rollback plan stated and credible for risky changes.
- Blast radius: users, regions, tenants, percentage of traffic. Canary or staged rollout
  available? Feature flag to disable without a redeploy?
- Timing: freeze windows, weekends, on-call load, other risky deploys landing at the same time.

## 5. Verify cheap claims

- Run tests, type checker, and linter locally when the checkout is the user's own code.
- Confirm CI actually exercised the change (see section 2).
- Never run commands against production, not even read-only ones. If current production health
  matters to the call, print the exact query or command for the user to run by hand.
- Unverifiable claims are stated as unknowns, and unknowns count against GO.

## 6. Output

```markdown
## Verdict: GO | GO WITH CONDITIONS | NO-GO

- **Why:** one or two sentences.
- **Biggest risk:** name it, or "None found".
- **Conditions:** the exact conditions that must hold before merge (GO WITH CONDITIONS), or what
  would flip NO-GO to GO.

### The four questions

- **Downtime?** yes/no + one line why.
- **Alerts or pages?** yes/no + which ones, expected or not.
- **Trouble?** the 1-3 risks that drive the verdict, one line each. "None found" if none.
- **No-op?** yes/no + evidence of reachability.

### Risk register

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |

### Watch after merge

Exact dashboards, metrics, or log patterns to watch, and for how long. Omit for no-op changes.

### Open questions

Unknowns the user must resolve before merging. Each one is a question, not a guess.

### Scope
```

Keep the verdict block to six lines or fewer. A reader who stops there must know the call and
the main reason. Order the risk register by impact. A NO-GO verdict must name the blocking
finding. Omit empty sections except the verdict, the four questions, and scope.
