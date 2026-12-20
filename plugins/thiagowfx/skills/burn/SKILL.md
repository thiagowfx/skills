---
name: burn
description: Tear down the current git worktree and branch once the work is done, then end the session. Deletes the local worktree and local branch even when the branch's PR is still open — an open PR is never a reason to stop. When the current directory is the main worktree (a plain clone), deletes only the local branch (the "git bd" equivalent) and keeps the worktree. Use when the user says "burn", "/burn", "burn this", "delete this worktree", "clean up this branch and worktree", "delete the local branches/worktrees", or wants the current checkout destroyed and the session closed.
disable-model-invocation: true
---

Delete the current git worktree (when it is not the main one) and its local branch, then wrap
up the session. When the current directory IS the main worktree (a plain clone), burn the
local branch only — the `git bd` equivalent — and keep the worktree. This is destructive:
verify first, burn second.

Core rule: the local worktree and local branch are always burnable once their commits are
pushed. An open PR does NOT block the burn — the PR lives on the remote, so it stays open
and mergeable after the local copies are gone. Only the REMOTE branch deletion waits for the
PR to be merged or closed.

Hard rule: non-pushed work is never deleted. Uncommitted changes, unpushed commits, and
branches with no upstream all stop the burn. There is no discard path.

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

- The current directory is not inside a git worktree at all. Report and stop.
- The current branch is the default branch.
- There are uncommitted changes. Non-pushed work is never deleted. List them and stop;
  suggest committing and pushing first, then re-running the burn.
- There are unpushed commits. Non-pushed work is never deleted. List them and stop; suggest
  pushing first, then re-running the burn.
- There is no PR and no upstream. Nothing on the remote preserves the work; stop.

Explicitly NOT stop conditions:

- The current directory is the main worktree (a plain clone, not a linked worktree). Burn
  the local branch only, per section 3b; never delete the main worktree itself.
- The branch's PR is still open. Burn the local worktree and local branch; keep the remote
  branch. Report the PR URL and state that it stays open and mergeable.
- The branch is not merged into the default branch. Expected for open PRs; covered by the
  unpushed-commits check above, not by merge state.

Never retry a failed removal with `--force`. A failed `git worktree remove` means
non-pushed work is present; go back to the safety checks instead of forcing.

When the work is unfinished and should continue in another session or harness, suggest running `/handoff` first, then return here to burn.

## 3. Burn

### 3a. Linked worktree (current directory is not the main worktree)

Run from the main worktree path — once the current worktree is removed, the old cwd no longer exists, so switch first:

1. `cd <main worktree path>`
2. `git worktree remove <current worktree path>`
3. `git branch -d <branch>` — when this fails, verify every commit is on the remote
   (`git log <upstream-remote>/<branch>..<branch> --oneline` is empty), then use
   `git branch -D <branch>`.
   This is the normal path for open PRs and for squash-merged PRs; it is safe because the
   commits are preserved on the remote.
4. Delete the remote branch only when its PR is merged or closed, on the remote that hosts
   it (origin, or the fork when the PR is from a fork): `git push <remote> --delete <branch>`.
   When the PR is open, keep the remote branch and say so.

### 3b. Main worktree (current directory is the main worktree — a plain clone)

The `git bd` equivalent: burn the local branch only. The worktree stays; there is no second
checkout to switch from, so switch the main worktree itself to the default branch first.

1. `git switch <default branch>`
2. `git pull --ff-only`
3. `git branch -d <branch>` — same fallback as 3a: verify every commit is on the remote, then
   `git branch -D <branch>`.
4. Delete the remote branch only when its PR is merged or closed, on the remote that hosts
   it: `git push <remote> --delete <branch>`. When the PR is open, keep the remote branch
   and say so.
5. Never delete the main worktree directory. When the clone itself is also disposable, say
   so and let the user decide — that is outside the burn.

## 4. End the session

Report one short summary: the worktree path deleted (linked worktree) or kept (main
worktree), the branch deleted (local always, remote when applicable), and the PR it
belonged to — including "remote branch kept, PR stays open" when that applies.

Then end the session: call the `finish_and_exit` tool. It requests a graceful shutdown
that runs once the agent goes idle, so the summary prints before pi exits. The tool
comes from the quit extension in the thiagowfx-skills package. If the tool is not
available, state that the session is done and the user can close it. Do not start new
work afterwards.
