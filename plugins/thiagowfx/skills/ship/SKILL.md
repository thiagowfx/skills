---
name: ship
description: Commit any pending changes and open a pull request for review. Use whenever the user says "/ship", "ship it", "send a PR", "open a PR", "commit and PR this", "put this up for review", or wants their current work turned into a reviewable PR — branching off the default branch automatically when needed.
argument-hint: "[reviewer]"
model: sonnet
allowed-tools: Bash(cat:*), Bash(gh api user:*), Bash(gh repo view:*), Bash(gh pr create:*), Bash(gh pr edit:*), Bash(gh pr view:*), Bash(git add:*), Bash(git checkout:*), Bash(git commit:*), Bash(git diff:*), Bash(git log:*), Bash(git push:*), Bash(git rev-parse:*), Bash(git status:*), Bash(git symbolic-ref:*), Bash(test:*)
---

Commit all changes and create a pull request. Follow these steps:

## Gather Context

! gh api user --jq .login
! git rev-parse --show-toplevel
! git rev-parse --abbrev-ref HEAD
! git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null || echo "origin/HEAD unset"
! git status
! git diff
! git diff --staged

The default branch is whatever `refs/remotes/origin/HEAD` points at (e.g. `origin/main`). If that
ref is unset, query `gh repo view --json defaultBranchRef --jq .defaultBranchRef.name` and verify
that `refs/remotes/origin/<default>` exists with `git rev-parse --verify`. Stop if the default
branch or its remote ref cannot be resolved. Call the result `<default>` below.

## Step 1: Commit Changes

- Stage all changes: `git add -A`
- Generate a conventional commit message based on the changes (e.g., `feat:`, `fix:`, `refactor:`, `docs:`, `chore:`)
- Create the commit with the generated message
- If there are no changes to commit, skip to Step 2

## Step 2: Verify Prerequisites

- Run `git log origin/<default>..HEAD --oneline` to list the commits this branch is ahead by
- Check that there are commits to push
- If no commits exist, stop and inform the user: "No commits to push. Create commits first."

## Step 3: Handle Branch Creation

- If the current branch is `<default>` (i.e. you're sitting on the default branch), create a new branch first:
  - Generate a descriptive branch name based on the changes
  - Prefix it with the GitHub username and slash (e.g., "username/feature-name")
  - Use `git checkout -b <branch-name>` to create and switch to it

## Step 4: Push the Branch

- Set `<branch-name>` to the current branch (newly created or existing).
- Push with upstream tracking: `git push -u origin <branch-name>`
- If push fails, report the error and stop

## Step 5: Check for Existing PR

- Run `gh pr view --json url,state` to check if a PR already exists for this branch
- If a PR exists and state is "OPEN":
  - Output: "Pushed to existing PR: {url}"
  - Stop here, do not continue to Step 6
- If a PR exists but state is "MERGED" or "CLOSED", continue to Step 6 (create a new PR)
- If no PR exists, continue to Step 6

## Step 6: Check for PR Template

- Check for PR template in these locations (in order of priority):
  1. `.github/PULL_REQUEST_TEMPLATE.md`
  2. `PULL_REQUEST_TEMPLATE.md` (repository root)
  3. `docs/PULL_REQUEST_TEMPLATE.md`
- Use `test -f <path>` to check existence, then `cat` to read the first one found
- If a template exists, use it as the structure for the PR description

## Step 7: Create PR

- Analyze all commits and changes to create a concise PR description
- If a template was found in Step 6, follow its structure and fill in all sections
- Include a "Verification" section in the PR description:
  - When the session context has verification evidence (test runs, builds, lint
    checks, manual smoke tests, commands with their observed output), list the
    exact commands that were run and their results
  - When the session has no verification evidence, give the reviewer concrete
    steps to verify the change themselves (commands to run, expected results)
  - Skip the section only when verification does not apply (e.g. pure docs or
    comment changes)
- When the remote is on GitHub and the changes involve more than file renames or single-line edits, include a
  Mermaid diagram in the PR description to visually illustrate the change
  (e.g., flowchart of new logic, architecture of added components, before/after
  state). Skip the diagram for typo fixes, config tweaks, or other trivial changes.
- Create PR with reviewers: `gh pr create --title "<title>" --body
  "<description>" --reviewer $ARGUMENTS`
- If $ARGUMENTS is empty, omit the --reviewer flag
- Output: "Created new PR: {url}"

## Next step

When a PR was created or updated, suggest running `/pr-pass` to watch CI and fix any
failures until the checks pass. Suggest it by name in your output; do not run it
yourself in the same pass. Skip the suggestion when there was nothing to push.
