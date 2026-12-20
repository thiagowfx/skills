---
name: scout
description: Deep research on a topic or question across every source the harness can reach — public web, internal docs and wikis, MCP servers, Slack and chat, ticket trackers, code, and personal notes (Obsidian, second brain) — then write a cited report with a short executive summary, a structured breakdown, options, and actionable next steps. Use whenever the user says "/scout", "research", "research this", "deep dive", "dig into", "investigate options for", "what do we know about", "help me decide between", "prior art for", or needs background before a decision or before writing a design or implementation one-pager.
argument-hint: "topic or question to research"
---

Research this topic in depth and write a report: $ARGUMENTS

The report serves one of two purposes. Find out which one before you start, because it shapes the
whole report:

- **Decision** — the reader must pick between options. The report compares them and recommends one.
- **Design seed** — the reader will write a one-pager (design or implementation proposal) next. The
  report gives the problem, constraints, prior art, and a proposed approach to build on.

If the topic is too vague to research, or the purpose is unclear and the guess changes the report,
ask the user. Ask all questions in one batch (purpose, scope, constraints, deadline, known
options). Otherwise state your assumptions in the report and continue.

## 0. Check the Obsidian cache first

Before any live research, search the user's personal notes (Obsidian vault, second brain) for
prior work on this topic. The vault is the scout cache: earlier scout reports, topic notes, and
session journals often already answer part of the question, and reusing them saves the cost of
re-fetching and re-processing the same sources.

- Find the vault path in the agent instructions or common locations. Check these places, in
  order:
  1. `98 agents/reports/` — prior scout reports. List recent months first
     (`98 agents/reports/YYYY-MM/`), then search all of them with `rg -i` for the topic and its
     synonyms.
  2. `topics/` — living notes per project or problem.
  3. `98 agents/sessions/` and the rest of the vault — search with `rg -i`.
- When you find a relevant note or report, treat it as a cached finding: read it, record its
  date, and check whether it is still current (links still valid, systems still in place,
  recommendation already acted on). Reuse what holds; re-research only what is stale or missing.
- State in the report's Context section which cached notes you reused and which you invalidated
  as stale.
- If the vault has nothing on the topic, say so in the research log and continue with live
  research.

## 1. Inventory the sources

Find out which sources this session can reach. Do not assume — probe. List the tools, MCP
servers, CLIs, and local paths that exist, and note which ones are absent or fail auth.

Check each category:

- **Public web** — web search and fetch tools.
- **Internal docs** — documentation search, wikis, and knowledge bases (Confluence, Quip,
  Google Drive, internal doc portals), often exposed as MCP servers.
- **Chat** — Slack, Teams, or similar: channel history, threads, and search.
- **Tickets and incidents** — issue trackers, bug databases, incident and postmortem records.
- **Code** — local repos, `gh` / GitHub search, Sourcegraph or other code search. Code and commit
  history show what a system really does, not what a doc claims.
- **Personal notes** — Obsidian vaults, second-brain wikis, journals. Look for a vault path in the
  agent instructions or common locations; search it with `rg -i`. Step 0 already checked the
  vault for prior reports on this exact topic; this pass is for adjacent context — people,
  systems, past decisions — that the topic search may have missed.
- **Agent instructions** — `AGENTS.md`, `CLAUDE.md`, and loaded skills often name the team, the
  systems, and the preferred internal tools.

## 2. Plan the research

Break the topic into 3–7 sub-questions, after subtracting what the vault cache (step 0) already
answered. For each remaining one, pick the sources most likely to answer it:

- Internal sources answer "how do *we* do this here": current systems, past decisions, owners,
  constraints, earlier attempts, and why they stopped.
- External sources answer "how does the industry do this": the state of the art, vendor and
  project docs, benchmarks, known pitfalls.

Run independent searches in parallel. If the harness supports subagents, give each sub-question
to its own subagent and tell it to return findings with citations.

## 3. Gather

- Go broad first, then go deep on the threads that matter. Follow links, references, and named
  people or projects to their primary source.
- Prefer primary sources: official docs, source code, specs, ADRs, the decision thread itself.
  Treat chat messages and blog posts as leads or opinions, not facts.
- Record the date of each source. Flag stale material. Check that a project or approach is still
  current before you recommend it.
- Search with several phrasings and synonyms. Internal names often differ from public names.
- Keep a research log: each source you checked and each search that returned nothing useful. An
  empty search is a finding, too.
- Stop when new sources stop adding new facts, not when you have read a fixed number.

**Do not leak internal data.** Never put internal project names, hostnames, customer data, or
other confidential terms into a public web search or a public tool. Phrase external searches in
generic terms.

## 4. Verify

- Cross-check each key claim against a second, independent source. If you cannot, say so.
- Keep facts apart from inference. Mark each inference as such.
- When sources disagree, report both sides and say which one you trust more, and why.
- Give each finding that drives the recommendation a confidence level: high, medium, or low.
- Never invent a URL, a document title, a quote, or a number. Cite only what you opened.

## 5. Write the report

Focus on guidance and clarity. The reader must be able to act on the report or turn it into a
one-pager without redoing the research. Use short sentences, plain words, and tables to compare
options. Cite every factual claim inline with a numbered reference, for example `[3]`.

Use this structure. Drop a section when it does not apply; do not pad it.

```markdown
# Scout: <topic>

<date> · Purpose: Decision | Design seed · Scope: <one line>

## Executive summary

<3–5 bullets, 80 words at most. The answer or recommendation first, with its confidence. Then the
one or two facts that drive it, and the next step.>

## Context

<The problem, why it matters now, constraints, and assumptions you made.>

## Findings

### <Theme or sub-question 1>

<Findings, with citations. Use subsections as needed.>

### <Theme or sub-question 2>

## Options

| Option | How it works | Pros | Cons | Cost / effort | Risk |
| --- | --- | --- | --- | --- | --- |

## Recommendation

<The option you recommend and why. What would change your mind.>

## Action plan

1. <Concrete step.> Check: <how to tell it is done.>

## One-pager seed

<For a design seed only: problem statement, goals, non-goals, proposed approach, alternatives
considered, open risks. Write it so the user can paste it into a one-pager template.>

## Open questions

<Unknowns, gaps in the research, and who or what can answer each one.>

## Sources

1. <Title> — <URL or path> — <internal | external> — <date>

## Research log

<Sources and searches you checked, including the ones that returned nothing, and sources that
were not available in this session.>
```

## 6. Deliver

- Save the report as a Markdown file. Never save it in the current repo. Pick the first location
  that applies:
  1. The destination the user named.
  2. A tries directory, if one exists. Use the one that the agent instructions name. Otherwise
     check `~/Workspace/tries-ai`, then `~/Workspace/tries`. Do not create a tries directory that
     does not exist. Create `<tries>/<YYYY-MM-DD>-scout-<slug>/` and save the report there as
     `report.md`.
  3. If no tries directory exists, the OS temporary directory, as
     `scout-<YYYY-MM-DD>-<slug>.md`.
- If an Obsidian vault is available (path from the agent instructions or a known location) and
  it has a top-level `98 agents/` directory, also save a copy of the report there under
  `98 agents/reports/YYYY-MM/`. This copy is what step 0 searches on the next run, so keep the
  citations and the research log in it. Follow the session-note filename convention:
  `YYYY-MM-DD HHMM - <slug>.md` (local time), for example
  `98 agents/reports/2026-11/2026-11-02 1555 - hello-py.md`. Create the `reports/YYYY-MM/`
  directories if they do not exist. If the vault requires tags on new notes (for example
  `llm-generated`), add the required YAML frontmatter to the copy.
- In the final reply, show the executive summary, list the section headings, and give the
  absolute path to the file (and to the vault copy, if one was saved).
- Offer the next step that fits the purpose: write the one-pager, grill the plan, or dig deeper
  into one open question.
