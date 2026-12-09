---
name: burn
description: Tear down the current git worktree and branch once the work is done, then end the session. Deletes the local worktree and local branch even when the branch's PR is still open — an open PR is never a reason to stop. Use when the user says "burn", "/burn", "burn this", "delete this worktree", "clean up this branch and worktree", "delete the local branches/worktrees", or wants the current checkout destroyed and the session closed.
disable-model-invocation: true
---

Delete the current git worktree (when it is not the main one) and its local branch, then wrap
up the session. This is destructive: verify first, burn second.

Core rule: the local worktree and local branch are always burnable once their commits are
pushed. An open PR does NOT block the burn — the PR lives on the remote, so it stays open
and mergeable after the local copies are gone. Only the REMOTE branch deletion waits for the
PR to be merged or closed.

## 1. Gather facts

From the current directory, run:

- `git branch --show-current` — the branch to burn.
- `git worktree list --porcelain` — the first entry is the main worktree; find the entry for the current directory.
- `git symbolic-ref --short refs/remotes/origin/HEAD` (fall back to `main`, then `master`) — the default branch.
- `git status --porcelain` — uncommitted changes.
- `git log @{u}..HEAD --oneline` — commits not yet pushed (skip when the branch has no upstream).
- `gh pr view --json state,url` — the branch's PR, when one exists.

## 2. Safety checks

Stop and report instead of deleting when any of these holds:

- The current directory is the main worktree, or is not inside a git worktree at all. Report the main worktree path and stop.
- The current branch is the default branch.
- There are uncommitted changes. List them and ask the user to confirm the discard before continuing.
- There are unpushed commits. They exist only locally and burning would lose them. List them and ask: push first, or discard.
- There is no PR and no upstream. Nothing on the remote preserves the work; ask before deleting.

Explicitly NOT stop conditions:

- The branch's PR is still open. Burn the local worktree and local branch; keep the remote
  branch. Report the PR URL and state that it stays open and mergeable.
- The branch is not merged into the default branch. Expected for open PRs; covered by the
  unpushed-commits check above, not by merge state.

Never retry a failed removal with `--force` on your own; only after the user confirms the discard.

When the work is unfinished and should continue in another session or harness, suggest running `/handoff` first, then return here to burn.

## 3. Burn

Run from the main worktree path — once the current worktree is removed, the old cwd no longer exists, so switch first:

1. `cd <main worktree path>`
2. `git worktree remove <current worktree path>`
3. `git branch -d <branch>` — when this fails, verify every commit is on the remote
   (`git log origin/<branch>..<branch> --oneline` is empty), then use `git branch -D <branch>`.
   This is the normal path for open PRs and for squash-merged PRs; it is safe because the
   commits are preserved on the remote.
4. Delete the remote branch only when its PR is merged or closed: `git push origin --delete <branch>`.
   When the PR is open, keep the remote branch and say so.

## 4. End the session

Report one short summary: the worktree path deleted, the branch deleted (local always, remote
when applicable), and the PR it belonged to — including "remote branch kept, PR stays open"
when that applies. Then state that the session is done and the user can close it. Do not
start new work afterwards.
