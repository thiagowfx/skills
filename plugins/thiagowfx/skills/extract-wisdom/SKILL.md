---
name: extract-wisdom
description: Extract knowledge from one or more sources (Google Docs, Confluence or Notion pages, wikis, Slack threads, web pages, files) into a target the user names (a docs tree, wiki, README, ADRs, another doc). Use when the user says "/extract-wisdom", "extract wisdom", "extract docs from X into Y", "migrate these docs", "move this doc into the repo docs", "capture this into the README/ADRs/wiki", or wants content moved between systems with reorganization, fact-checking, and full coverage. Unlike absorb (which writes to Obsidian), this writes wherever the user asks.
argument-hint: "from [source(s)] to [target — docs tree, wiki, README, ADRs, ...]"
---

Move knowledge from a source into a named target, reorganized for the reader. The usual
intent is to retire the source: the target must end up comprehensive.

## Step 1 — Parse the request

Identify the source(s) and the target. Both must be concrete: a URL, path, channel, or doc
tree. If either is missing or ambiguous, ask before doing anything else.

Note any reviewers or shipping instructions in the request (e.g. names to request review
from, "open a PR when done") for Step 6.

## Step 2 — Extract the source

Pull the full content with the right tool for the source:

- Session/conversation: extract the findings from the current conversation, as `absorb`
  Step 1 does. Use this when the source is what this session learned and the target is
  outside the vault.
- Doc platforms (Google Docs, Confluence, Notion, Quip): the matching skill, MCP server,
  or CLI. Use the spreadsheet export for spreadsheets. Follow links to attached or child
  documents when their content belongs to the topic.
- Internal web pages: the internal-fetch MCP or CLI configured in this environment (it
  handles SSO); standard web-fetch tools fail on internal hosts.
- Slack: the Slack MCP (read the full thread, not just the parent message).
- GitHub: `gh` (PRs, issues, wikis, files).
- Local files: read them directly.

Capture everything: prose, tables, code blocks, runbooks, diagrams. Download images and
attachments that the target needs. Skip nothing at this stage; selection happens later.

## Step 3 — Study the target

Before writing, learn how the target is organized:

- Read its README/index and the pages adjacent to where the content will land.
- Match the existing conventions: file layout, naming, frontmatter, heading levels, tone,
  link style, and any docs-platform rules (sidebar config, index pages that must list new
  pages).
- Plan the mapping: which source sections go to which existing pages, which need new pages,
  and which existing pages need reorganization to absorb the new content.

Reorganize freely. It is acceptable — and often right — to break a monolithic source page
into several smaller pages, to split existing pages, and to create new ones.

Optimize for two readers:

- The oncall, who must find one fact fast: descriptive headings, scannable structure,
  runbooks and procedures kept atomic, no buried commands.
- The new hire, who reads front to back: a sequence that flows naturally, concepts before
  procedures, links from overview pages into detail pages.

## Step 4 — Verify before you write

Sources are often stale. Optimize for correctness, not fidelity to the source:

- Check factual claims against the code, config, and live systems the docs describe
  (command names, file paths, flags, URLs, dashboard names, ownership).
- Fix outdated statements when you can verify the correct current state.
- Omit what is outdated and unverifiable, or clearly superseded. When you drop something
  the source asserted, record it in the final report so the user knows it was deliberate.
- Mark checked facts as "Checked:" (with the source) and unverified memory as
  "From memory:" per the user's global instructions.

## Step 5 — Write the target

- Apply the plan from Step 3. Use Edit for existing pages and Write for new ones.
- Preserve all verified information from the source. The target replaces the source; a
  reader must never need to go back.
- No secrets, tokens, or pasted logs. Condense noise; keep signal.
- Add cross-links between the new pages and the surrounding docs.
- Update any index/sidebar/navigation files the target's platform requires.

Then do a coverage pass: walk the extracted source content section by section and confirm
each one either landed in the target or was deliberately dropped in Step 4. Fix gaps.

## Step 6 — Ship

- If the request named reviewers or asked to ship, hand off to the `ship` skill with those
  reviewers. The PR description must state the source being replaced, the coverage
  guarantee, and what was omitted or corrected as outdated.
- Otherwise, report: pages created/changed (with paths), what was reorganized, what was
  omitted or corrected as stale, and anything that remains unverified.
