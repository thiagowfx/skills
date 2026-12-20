---
name: incident
description: Search past incidents, tickets, and chat threads for precedent of an issue before filing a new one or asking for support. Use whenever the user says "/incident", "has anyone seen this before", "search for precedent", "is this a known issue", "check if this was reported", "any past incidents like this", or has an error message, alert, or problem and wants to find existing reports of it first — in Slack threads, Radar, GitHub issues, incident platforms (PagerDuty), or docs.
---

Search for precedent of this issue: $ARGUMENTS

The user has an issue, problem, error, or task. Before a new ticket is filed or a
support channel is asked, your job is to answer one question: **has anyone seen this
before?** Find every prior report that matches, and list them.

## Rules

- **Search before you conclude.** A negative result ("no precedent found") is only valid
  after you searched every system you can reach. Say which systems you searched and
  which you could not reach.
- **Do not fix the issue.** This skill stops at precedent. Root-causing is
  `investigate`'s job; fixing is `solve`'s job.
- **Quote, do not paraphrase.** Link each hit to its source. Copy the exact error string
  or symptom that matched. The user must be able to open the link and check the match
  themselves.
- **Match loosely, rank strictly.** The same problem appears under different words.
  Search synonyms and partial error strings. Then rank hits by how close the symptoms
  are, not by recency.

## Method

1. **Extract search terms** from the input: exact error strings (quoted), service and
   component names, ticket IDs, hostnames, user or account IDs, request IDs, HTTP status
   codes, stack trace frames. Distill the symptom into one sentence.

2. **Search each reachable system.** Use the tools actually available in this session —
   MCP servers, CLIs, APIs. Inventory them first; do not assume. Typical sources:
   - **Slack**: search support channels, team channels, and incident channels by the
     error string and the symptom sentence. Past threads often hold a workaround or a
     "known issue, see ticket X" reply.
   - **Ticket trackers**: Radar, GitHub issues, JIRA — whatever this environment has.
     Search open and closed tickets. A closed ticket may hold the fix; an open ticket
     means the issue is already tracked.
   - **Incident platforms**: PagerDuty, Opsgenie, status pages (past
     incidents, postmortems, outage records for the service).
   - **Docs and wikis**: Quip, Confluence, internal doc search, runbooks, known-issue
     pages.
   - **Code**: grep the source, or search across repos with Sourcegraph or GitHub code
     search, for the error string. The code that emits it often names the failure mode
     and its handling.
   - **Personal notes**: the Obsidian vault. The user may have hit this before.

3. **Summarize each hit** in a few lines:
   - what the report is (ticket, thread, incident), with a link,
   - when it happened and its status (open, resolved, wontfix),
   - how it matches the current symptom,
   - what the outcome was: root cause, fix, workaround, or "never resolved".

## Report

- **Verdict**: precedent found / not found, and how strong the match is.
- **Hits**: one entry per precedent, ranked by closeness of the match. Include the link,
  the status, and the outcome (fix or workaround, if any).
- **Systems searched**: the full list, with the search terms used in each.
- **Gaps**: systems you could not reach (no access, no tool), so the user can check
  them by hand.

## Next step

- **Precedent found, still open**: suggest adding to the existing ticket or thread
  instead of filing a new one.
- **Precedent found, resolved**: suggest trying the recorded fix or workaround.
- **No precedent**: suggest running `/investigate` to root-cause it, then filing a new
  ticket with the findings.

Suggest each skill by name; do not run them yourself in the same pass.
