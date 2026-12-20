---
name: precedent
description: Search for prior art of a change, pattern, API, or approach before building it — shipped implementations, merged PRs, reverted attempts, rejected reviews, approved-but-never-built designs, and stale or abandoned drafts. Use whenever the user says "/precedent", "check for precedent", "has someone built this before", "prior art", "was this tried before", "any existing design for this", "did someone attempt this", or is about to write code or a design doc and wants to know what came before. For precedent of a broken or alerting production issue use `incident`; for open-ended research with a full report use `scout`.
---

Search for precedent of this work: $ARGUMENTS

The user is about to build something: a change, a pattern, an API, a tool, a design.
Before they write code or a design doc, your job is to answer one question: **has
someone done or tried this before, and what happened?** Include the attempts that
failed: rejected reviews, reverted merges, approved designs that were never built,
and drafts that went stale. Those carry the most useful signal — why it did not ship.

## Rules

- **Search before you conclude.** A negative result ("no precedent found") is only
  valid after you searched every system you can reach. Say which systems you searched
  and which you could not reach.
- **Do not design or build.** This skill stops at precedent. Planning is `plan`'s job;
  stress-testing an approach is `grill-me`'s job; building is `solve`'s job.
- **Quote, do not paraphrase.** Link each hit to its source: PR, commit, doc, thread,
  ticket. The user must be able to open the link and check it themselves.
- **Status before summary.** For each hit, establish its status first: shipped, merged
  then reverted, rejected in review, approved but never implemented, stale draft, or
  abandoned. The status decides what the hit is worth.
- **Reverts are the highest signal.** Someone tried it, it landed, and it was undone.
  Always search for reverts explicitly; never stop at "no open PR exists".

## Method

1. **Extract search terms** from the input: the pattern or API name, library and
   component names, the problem in one sentence, and synonyms for it. Prior attempts
   rarely use the same words.

2. **Search each reachable system.** Use the tools actually available in this session —
   MCP servers, CLIs, APIs. Inventory them first; do not assume. Typical sources:
   - **Current repo and git history**: grep the tree; search history for past and
     deleted code (`git log -S`, `git log --grep=revert`). A reverted or removed
     implementation is a full precedent with a postmortem attached.
   - **Code search and PRs**: GitHub (Enterprise) or Sourcegraph code search across
     orgs. Search merged PRs AND closed-unmerged PRs (`gh search prs --closed`). A
     closed-unmerged PR is a rejected attempt; read the review comments for the objection.
   - **Design docs and ADRs**: Quip, Confluence, internal doc sites, ADR directories in
     repos. Include docs marked deprecated or superseded — they name what replaced
     them, and why.
   - **Ticket trackers**: Radar, JIRA, GitHub issues. Search closed tickets too,
     especially ones closed as wontfix or duplicate; they record why the idea was
     declined or where it already lives.
   - **Chat**: Slack threads in team and domain channels. Decisions that never reached
     a doc often live here, including "we tried that in 2023, it broke X".
   - **Personal notes**: the Obsidian vault and the agent journal
     (`98 agents/sessions`, `98 agents/topics`). The user's own past sessions and
     abandoned side projects are precedent too.

3. **For each hit, record**:
   - what it is (PR, commit, doc, thread, ticket), with a link,
   - its status (shipped / reverted / rejected / approved-never-built / stale /
     abandoned),
   - how close the match is to the planned work,
   - **why it ended the way it did**: the review objection, the incident that caused
     the revert, the reason the design stalled. This is the point of the skill.

## Report

- **Verdict**: exact precedent / partial precedent / none found, and how strong the
  match is.
- **Hits**: one entry per precedent, ranked by closeness. Lead with the status, then
  the link, then the why.
- **Systems searched**: the full list, with the search terms used in each.
- **Gaps**: systems you could not reach, so the user can check them by hand.

## Next step

- **Shipped precedent**: suggest adopting or extending it instead of building new.
- **Reverted or rejected precedent**: name the objection or failure; suggest
  `/grill-me` to test whether the new approach survives it.
- **Approved but never built**: suggest reviving the existing design rather than
  writing a new one.
- **No precedent**: suggest `/plan` to design the change.

Suggest each skill by name; do not run them yourself in the same pass.
