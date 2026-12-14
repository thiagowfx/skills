---
name: catchup
description: Refresh context on the current checkout — the current branch, its staging area and uncommitted changes, its commits vs the base branch, its PR (CI status, body, review comments open and resolved), and the PROMPT.md queue when present. Use when the user asks to catch up, reorient, resume work, or inspect the state of the current context.
model: sonnet
allowed-tools: Bash(git status:*), Bash(git diff:*), Bash(git log:*), Bash(git branch:*), Bash(git merge-base:*), Bash(git remote:*), Bash(gh pr view:*), Bash(gh pr checks:*), Bash(gh api:*), Bash(ls:*), Bash(test:*)
---

Re-orient on the current context only: the current branch, its staging area, and its PR. Do NOT survey the whole repo — no other PRs, no worktrees, no stashes. Stay read-only. Recommend follow-up skills by name, but do not invoke them.

## Instructions

Gather the following in parallel where possible. Skip any that don't apply.

1. **Branch and staging area**: `git branch --show-current` and `git status` — staged, unstaged, and untracked files.
2. **Uncommitted diff**: `git diff` (and `git diff --staged` if anything is staged).
3. **Branch commits**: commits unique to this branch: `git log --oneline origin/<base>..HEAD`.
   For `<base>`, prefer the PR's `baseRefName` when known; otherwise use `origin/HEAD` (no network, unlike `git remote show origin`).
   In fork setups (upstream `origin`, fork remote `fork`), always diff against origin's default branch, not the branch's tracked upstream.
   If there is no upstream or the branch is the default branch, fall back to `git log --oneline -10`.
4. **Current branch's PR**: try `gh pr view --json number,title,state,url,body,headRefName,baseRefName,isDraft,mergeable,reviewDecision,reviews,comments,statusCheckRollup`.
   If no PR exists for this branch, say so and skip the rest of this step. If lookup fails for another reason, report that PR status is unavailable. If a PR exists:
   - Summarize title, state, draft status, base branch, mergeable status, review decision.
   - Summarize the PR body (intent of the change).
   - **CI status**: summarize `statusCheckRollup` (passing / failing / cancelled / pending; note `NEUTRAL` conclusions explicitly — they are not failures). Use `gh pr checks` for details on failing, cancelled, or pending checks. Distinguish no reported checks from passing checks.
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
5. **Handoff, plans, and prompt queue**: if `HANDOFF.md`, `plans/`, or `.plans/` exists at the repo root and relates to this branch or PR, read and summarize.
   If `PROMPT.md` exists at the repo root, summarize it: the number of entries and the next item. It is the user's queue of prompts and TODOs for future sessions. It is usually untracked (globally gitignored), so `git status` will not show it — check for it directly.

## Output

Concise summary of the current context. Lead with what needs attention:

- Uncommitted changes to commit or stash
- PR follow-up, when the PR is open (see below)
- Merge conflicts or unmergeable state
- Next step from HANDOFF.md / plan files, if any. When `PROMPT.md` has entries, name the next queue item and suggest `/whats-next` to take it.

For an open PR, group these two lines under **PR follow-up**. Include both when both need action; do not let one hide the other.

- **CI**: Name failing, cancelled, or pending checks. Suggest `/pr-pass` to fix or wait for them. If checks pass, none are reported, or status is unavailable, state that without a command.
- **Review**: Say what each actionable unresolved thread or current changes-requested review asks for, including requests made only in the review body. Suggest `/address-pr-comments` for actionable feedback.
  Do not suggest it for resolved or superseded feedback, approval, or a review that is still pending. If feedback has been addressed and is waiting on re-review, say so.
  If threads could not be fetched, report that gap instead of claiming there is no feedback.

For closed or merged PRs, summarize the state without recommending either follow-up skill. Do not add a PR follow-up section when no PR exists or lookup failed.
