---
name: evidence
description: Materialize the claims, findings, and statements of the current session (or the ones the user names) into verifiable evidence — log query links, dashboard URLs, graphs, screenshots, exact commands with expected output, file:line references — so a human can check each claim with their own eyes. Use whenever the user says "/evidence", "materialize", "materialize this", "show me the evidence", "prove it", "back that up", "link me to the evidence", "materialize your claims", "where can I see that", "source?", or wants claims tied to checkable sources instead of taken on trust.
---

Materialize the evidence for these claims: $ARGUMENTS

If $ARGUMENTS is empty, use the claims and findings from the current session.

Your job: for each claim, produce evidence a human can verify on their own — a link
to click, a command to run, a file to open. The human must not have to trust you.

To prove that a change or feature works by running it, use `verify` instead.

## Rules

- **One claim, at least one piece of evidence.** Every claim gets evidence. A claim
  with no obtainable evidence is marked UNVERIFIED — never dropped, never passed off
  as verified.
- **Evidence must be reproducible.** A screenshot alone is not enough. Pair every
  image with the query, command, or URL that regenerates it, including time range
  and filters.
- **Prefer durable links over pasted output.** Grafana/Kibana/Datadog/Splunk URLs with the
  query and time range embedded, permalinks to log lines, commit SHAs, PR URLs,
  `file:line` references. Pasted output rots; a link lets the human re-check later.
- **When no link exists, give the exact command.** Ready to paste: full flags, no
  placeholders, no `<like-this>`. State the expected output so the human can compare.
- **Check each piece of evidence before you present it.** Run the command yourself.
  Open the URL yourself. Never present evidence you have not checked.
- **Bind evidence to a time.** State the time range and timezone. A graph or log
  excerpt without its time range is not evidence.
- **Quote the smallest sufficient span.** The log lines that matter, not the whole
  file. The panel, not the whole dashboard. The function, not the repo.
- **Evidence over interpretation.** Separate "the log shows X" (the human verifies
  X) from "X means Y" (your inference — label it as such).
- **If the evidence contradicts a claim, say so.** Correct the claim. Do not bend
  the evidence to fit it.

## Method

1. **List the claims.** Extract each factual claim from the session or the argument.
   One claim per line, numbered. Skip opinions and plans; keep checkable facts.

2. **Find the primary source for each claim.** The raw log, the metric query, the
   code, the API response. Secondary sources (summaries, dashboards built on
   queries, another agent's report) are supporting evidence, never primary.

3. **Collect the evidence.** Run the query. Generate the link with query and time
   range embedded. Capture the graph or screenshot when a visual carries the point.

4. **Cross-check.** Does the evidence actually show what the claim says? Check the
   time range, the filters, the units, the environment (prod vs staging). A link
   that shows the wrong thing is worse than no link.

5. **Present.** One entry per claim, using the format below.

## Output

One entry per claim:

- **Claim #N**: restated in one sentence.
- **Evidence**: the link(s) and/or command(s). For commands, add the expected
  output in one line. For links, say what the human should see when they open it.
- **Status**: one of
  - **VERIFIED** — the evidence confirms the claim.
  - **CONTRADICTED** — the evidence refutes the claim; state the corrected claim.
  - **UNVERIFIED** — no evidence obtainable; state exactly what would be needed
    (access, a system, a command the human must run).

End with a short **How to spot-check** section: the 2-3 fastest checks the human
can do to confirm the whole batch, fastest first.
