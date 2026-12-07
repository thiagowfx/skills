---
name: catchup
description: Refresh context on the current checkout — the current branch, its staging area and uncommitted changes, its commits vs the base branch, and its PR (CI status, body, review comments open and resolved). Use when the user asks to catch up, reorient, resume work, or inspect the state of the current context.
model: sonnet
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git branch:*), Bash(git merge-base:*), Bash(git remote:*), Bash(gh pr view:*), Bash(gh pr checks:*), Bash(gh api:*), Bash(ls:*), Bash(test:*)
---

Re-orient on the current context only: the current branch, its staging area, and its PR. Do NOT survey the whole repo — no other PRs, no worktrees, no stashes.

## Instructions

Gather the following in parallel where possible. Skip any that don't apply.

1. **Branch and staging area**: `git branch --show-current` and `git status` — staged, unstaged, and untracked files.
2. **Uncommitted diff**: `git diff` (and `git diff --staged` if anything is staged).
3. **Branch commits**: commits unique to this branch: `git log --oneline origin/<base>..HEAD`.
   For `<base>`, prefer the PR's `baseRefName` when known; otherwise use `origin/HEAD` (no network, unlike `git remote show origin`).
   In fork setups (upstream `origin`, fork remote `fork`), always diff against origin's default branch, not the branch's tracked upstream.
   If there is no upstream or the branch is the default branch, fall back to `git log --oneline -10`.
4. **Current branch's PR**: try `gh pr view --json number,title,state,url,body,headRefName,baseRefName,isDraft,mergeable,reviewDecision,reviews,comments,statusCheckRollup`. If no PR exists for this branch, say so and skip the rest of this step. If a PR exists:
   - Summarize title, state, draft status, base branch, mergeable status, review decision.
   - Summarize the PR body (intent of the change).
   - **CI status**: summarize `statusCheckRollup` (passing / failing / pending; note `NEUTRAL` conclusions explicitly — they are not failures). Use `gh pr checks` for details on failing or pending checks.
   - **Reviews and conversation comments**: summarize `reviews` (who approved or requested changes, and any prose body — a changes-requested review with no inline comments would otherwise be missed) and `comments` (top-level conversation, including bot comments, briefly).
   - **Review comments, open and resolved**: fetch review threads via GraphQL:

     ```sh
     gh api graphql -F owner=':owner' -F repo=':repo' -F number=<PR number> -f query='
     query($owner: String!, $repo: String!, $number: Int!) {
       repository(owner: $owner, name: $repo) {
         pullRequest(number: $number) {
           reviewThreads(first: 50) {
             nodes {
               isResolved
               isOutdated
               path
               line
               comments(first: 10) { nodes { author { login } body createdAt } }
             }
           }
         }
       }
     }'
     ```

     Summarize every thread: unresolved threads in full (file, line, author, what is asked), resolved/outdated threads briefly (one line each) so the user knows what was already addressed.
5. **Handoff and plans**: if `HANDOFF.md`, `plans/`, or `.plans/` exists at the repo root and relates to this branch or PR, read and summarize.

## Output

Concise summary of the current context. Lead with what needs attention:

- Uncommitted changes to commit or stash
- Failing or pending CI checks
- Unresolved review threads (and what each asks for)
- Merge conflicts or unmergeable state
- Next step from HANDOFF.md / plan files, if any

Brief and actionable — shortest path back to productive in this context.
