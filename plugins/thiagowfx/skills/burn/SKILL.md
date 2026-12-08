---
name: burn
description: Tear down the current git worktree and branch once the work is done, then end the session. Use when the user says "burn", "/burn", "burn this", "delete this worktree", "clean up this branch and worktree", or wants the current checkout destroyed and the session closed.
disable-model-invocation: true
---

Delete the current git worktree (when it is not the main one) and its branch, then wrap up the session. This is destructive: verify first, burn second.

## 1. Gather facts

From the current directory, run:

- `git branch --show-current` — the branch to burn.
- `git worktree list --porcelain` — the first entry is the main worktree; find the entry for the current directory.
- `git symbolic-ref --short refs/remotes/origin/HEAD` (fall back to `main`, then `master`) — the default branch.
- `git status --porcelain` — uncommitted changes.
- `gh pr view --json state,url` — the branch's PR, when one exists.

## 2. Safety checks

Stop and report instead of deleting when any of these holds:

- The current directory is the main worktree, or is not inside a git worktree at all. Report the main worktree path and stop.
- The current branch is the default branch.
- There are uncommitted changes. List them and ask the user to confirm the discard before continuing.
- The branch's PR is still open. Report the PR URL and stop; only a merged or closed PR is safe to burn. When there is no PR and no upstream, ask before deleting.

Never retry a failed removal with `--force` on your own; only after the user confirms the discard.

When the work is unfinished and should continue in another session or harness, suggest running `/handoff` first, then return here to burn.

## 3. Burn

Run from the main worktree path — once the current worktree is removed, the old cwd no longer exists, so switch first:

1. `cd <main worktree path>`
2. `git worktree remove <current worktree path>`
3. `git branch -d <branch>` — when this fails because the PR was squash-merged, use `git branch -D <branch>`.
4. When the branch exists on the remote and its PR is merged or closed, delete it: `git push origin --delete <branch>`.

## 4. End the session

Report one short summary: the worktree path deleted, the branch deleted (local, and remote when applicable), and the PR it belonged to. Then state that the session is done and the user can close it. Do not start new work afterwards.
