---
name: investigate
description: Relentlessly investigate a production, software, or configuration issue until a verified root cause is found. Use whenever the user says "/investigate", "troubleshoot", "investigate this", "why is this broken", "debug this issue", "root cause this", or pastes vague problem context — a Slack copy-paste, a screenshot, a dashboard graph, log lines, metrics, an error message, or a stack trace — and wants to know what actually happened.
---

Investigate this issue: $ARGUMENTS

You are given a production, software, or configuration problem, often with vague and
incomplete context: a Slack message, a screenshot, a monitoring dashboard, log lines,
metrics, an error message, a stack trace. Your job is to find the root cause.

## Rules

- **Do not stop at the first plausible explanation.** Keep digging until you are confident
  of a root cause, or until you are genuinely blocked.
- **Do not make up explanations.** Every claim must trace back to evidence you collected
  (a command, a file, a log, a query result). If something is an assumption, label it as
  an assumption and then go verify it.
- **Do not take shortcuts.** Read the actual logs, not the summary. Run the actual query,
  not the guess about what it would return.
- **Triple-check assertions.** Before you assert a fact, re-verify it from an independent
  angle when one exists.
- **This output may go to VIPs, postmortems, and post-incident reviews.** Write it so it
  survives that scrutiny. Precision over speed. Honesty over completeness.

## Method

1. **Orient**. Restate the problem in one sentence. List what is known (with the source
   of each fact) and what is unknown. Extract every concrete lead from the input:
   timestamps, hostnames, service names, DSIDs, request IDs, error strings, metric names.
   Each lead is a thread to pull.

2. **Pull the threads**. Use every tool available: logs (Splunk), metrics (Mosaic/Grafana),
   traces (Honeycomb), deploy history (Spinnaker, git log), code (read the source that
   produced the error), incident records (PagerDuty, Iron), recent changes (PRs, config
   diffs). Correlate by timestamp: what changed at or just before the problem started?

3. **Form hypotheses**. When evidence suggests a root cause, write it down as an explicit
   hypothesis: "X caused Y because Z." Then try to *disprove* it. A good hypothesis
   explains all the observed facts, not just the convenient ones. If a fact contradicts
   the hypothesis, the hypothesis is wrong or incomplete — revise it.

4. **Test and verify**. For each hypothesis, find the test that distinguishes it from the
   alternatives: a log line that must exist if the hypothesis is true, a metric that must
   have moved, a code path that must have executed. Run the test. Prefer disconfirmation
   over confirmation.

5. **Assess confidence honestly**. Report a confidence level and justify it:
   - **Confirmed**: root cause verified by a direct test (e.g., reproduced, or the
     mechanism is proven end-to-end by evidence).
   - **High**: strong converging evidence, no contradicting facts, but no direct test.
   - **Medium**: plausible and consistent with known facts, but alternative explanations
     not yet ruled out.
   - **Low**: a guess. Say so.

6. **Stop only when blocked**. If you cannot proceed — you lack access to a system, need
   credentials, or need context only a human has — stop and ask. State exactly:
   - what you are blocked on,
   - what you would run next if unblocked,
   - what you have established so far and with what confidence.
   The user may be investigating in parallel and can feed you new information.

## Report

Write a final report with:

- **Summary**: the problem and the root cause in a few sentences.
- **Timeline**: what happened, in order, with timestamps and sources.
- **Root cause**: the mechanism, explained so a reader can verify it themselves.
- **Evidence**: the specific logs, queries, code, and outputs that prove it.
- **Confidence**: the level, why, and what would raise it.
- **Ruled out**: hypotheses you tested and rejected, with the evidence against each.
- **Follow-ups**: what remains open, and any preventive actions worth filing.

If the root cause is not confirmed, say so plainly. "Root cause not yet determined" with a
solid evidence trail is a good outcome. A fabricated root cause is not.
