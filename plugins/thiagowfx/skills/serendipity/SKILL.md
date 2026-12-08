---
name: serendipity
description: Suggest unexpected, adjacent follow-ups the user didn't ask for. Use when the user says "anything else?", "serendipity", "what else?", "any other ideas?", "what's next?", "now what?", "what should I do next?", "where should we go from here?", or has just finished a task and wants to know what else is worth doing. Surface the surprising connections — related cleanups, latent bugs, quick wins, deeper "why" questions — that came up while working but weren't part of the request.
---

Generate serendipitous follow-up suggestions from the work just completed. This is not a summary of what was done — it is a list of things the user did NOT ask for that are now cheap, obvious, or newly visible.

## Sources of suggestions

Mine the session and the codebase for:

1. **Loose ends noticed in passing** — things seen while working that were out of scope: a TODO, a suspicious pattern, a stale comment, a missing test near the code that was touched, a doc that contradicts the code.
2. **Adjacent cleanups** — the same fix applied elsewhere ("you fixed X in file A; files B and C have the same pattern"), dead code the change makes removable, a refactor the change unblocks.
3. **Latent risks exposed by the change** — new edge cases, config that now drifts from docs, migration steps someone else will need.
4. **Quick wins** — one-command or one-line improvements: a prek hook, a README line, an alias, a version bump, a changelog entry.
5. **Deeper "why" questions** — something odd observed but not explained ("why does this exist at all?"), worth a `scout` or `investigate` run.
6. **Cross-skill hooks** — natural next steps using other skills: `bloggify` the story, `absorb` the learnings, `evidence` for a surprising claim, `handoff` if work is mid-flight.

## Output format

A short ranked list (aim for 3–7 items). For each:

- **One line**: what it is and why it's worth doing now.
- **Cost hint**: trivial / small / real work.
- Mark anything that is pure speculation clearly as such — suggestions must be grounded in something actually observed during the session, not generic best-practice filler.

## Rules

- Never invent suggestions. If nothing genuinely adjacent came up, say so in one line rather than padding with boilerplate ("add more tests", "improve docs").
- Don't re-propose things the user already saw and dismissed in this session.
- Don't propose anything that conflicts with project instructions (e.g. no new test setup where there's no precedent).
- End by asking which, if any, to pursue — do not start doing them unprompted.
