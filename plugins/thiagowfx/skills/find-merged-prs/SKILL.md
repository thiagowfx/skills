---
name: find-merged-prs
description: List the user's recently merged pull requests, grouped per day and then per repo within each day. Use whenever the user says "/find-merged-prs", "which PRs did I merge", "what merged recently", "show my merged PRs", "list merged PRs this week", or wants a recap of their merged pull requests across repos. Counterpart to find-ready-prs (which lists open PRs).
model: sonnet
allowed-tools: Bash(command -v:*), Bash(gh search prs:*), Bash(gh pr list:*), Bash(date:*)
---

List the user's merged PRs over a recent time window, grouped by day and then by repo. Read-only.

## Instructions

1. **Resolve the window.** Default: last 7 days. Use whatever the user asks for ("yesterday", "last 2 weeks", "since 2026-12-01"). Compute the start date as `YYYY-MM-DD`; on macOS use `date -v-7d +%Y-%m-%d`, on GNU date use `date -d '7 days ago' +%Y-%m-%d`.
2. **Search** merged PRs authored by the user:

   ```sh
   gh search prs --author @me --merged --merged-at ">=<start-date>" --limit 200 \
     --sort updated --order desc \
     --json url,title,repository,closedAt
   ```

   If the user uses a non-default GitHub host, honor `GH_HOST`. Raise `--limit` if the result looks truncated.
   For merged PRs, `closedAt` is the merge timestamp. The `--merged-at` filter selects on merge date, so no extra filtering is needed.
   If the user asked about "this repo" and you are inside a git repo, add `-R <owner/repo>` (use `gh pr list --state merged --author @me -R <repo> --json url,title,closedAt --limit 100` instead if search misbehaves on that host).
3. **Sort, then group**: sort all PRs by `closedAt` descending (most recent first) before grouping — the search
   result order is not guaranteed. Then group by the date part of `closedAt` (convert to the user's local timezone
   when the times matter; otherwise the UTC date is fine — say which one you used), then by
   `repository.nameWithOwner` within each day. Print days newest first, and PRs within each group newest first.
4. **Report** as nested lists, one section per day:

   ```text
   ## 2026-12-08
   - acp-tools/icloud-platform-internal-hub
     - [acp-tools/icloud-platform-internal-hub#250](url) — title
   - iCloud/icloud-monorepo
     - [iCloud/icloud-monorepo#98850](url) — title
     - ...
   ```

   Keep PR links clickable, titles on one line. End with a one-line total ("N PRs across M repos over D days").

## Rules

- Read-only: never merge, close, or edit anything.
- If the window returns nothing, say so and suggest widening it (e.g. last 30 days).
- Do not include PRs the user reviewed or was assigned to — only PRs the user authored. Mention this if the user seems to want reviewed work instead.
