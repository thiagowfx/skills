---
name: address-pr-comments
description: Fetch unresolved review comments on the current branch's PR, process them into tracked tasks, and resolve them via code fixes or thread replies. Use whenever the user says "address PR comments", "/address-pr-comments", "respond to the review feedback", "the reviewer left comments", "fix what the reviewer asked", or a code review on their PR requested changes — even if they don't name the PR explicitly.
---

# Address PR Comments

Fetch unresolved review comments on the current branch's PR, turn them into tracked tasks, and resolve each one with a code fix or a thread reply.

## Instructions

### Step 1: Identify the PR

- Run `gh pr view --json url,number,headRefName` to find the PR for the current branch
- If no PR exists, stop and tell the user

### Step 2: Fetch Review Comments

- Fetch all review comments:

  ```bash
  gh api repos/{owner}/{repo}/pulls/{number}/comments --paginate
  ```

- Also fetch top-level review bodies:

  ```bash
  gh api repos/{owner}/{repo}/pulls/{number}/reviews --paginate
  ```

- Also fetch top-level conversation comments (these are issue comments, not review comments):

  ```bash
  gh api repos/{owner}/{repo}/issues/{number}/comments --paginate
  ```

- Filter to unresolved comments (not outdated, not resolved). Ignore bot comments.
- Group comments by file and thread (use `in_reply_to_id` to reconstruct threads)

### Step 3: Summarize Comments

Present a numbered summary of all unresolved comments:

- Who left the comment
- Which file and line it applies to
- What the comment is asking for
- Quote the comment text briefly

Ask the user which comments to address (default: all).

Create one tracked task per comment to address (use the `todo` tool). Work through them one at a time; mark each task in_progress when you start it and completed when it is resolved.

### Step 4: Resolve Each Comment

For each selected comment, first decide the resolution type:

- **Code fix**: the comment asks for a change to the code.
- **Thread reply**: the comment is a question, or the code is already correct and needs an explanation.
- **Skip**: the comment is unclear or you disagree with it. Flag it to the user instead of guessing.

For a code fix:

1. Read the relevant file and surrounding context
2. Understand what the reviewer is asking for
3. Make the requested change

For a thread reply, reply in the comment thread:

```bash
gh api repos/{owner}/{repo}/pulls/{number}/comments -f body="<reply>" -F in_reply_to=<comment_id>
```

`in_reply_to` works only for inline review comments. For a top-level conversation comment, post a new top-level comment instead:

```bash
gh api repos/{owner}/{repo}/issues/{number}/comments -f body="<reply>"
```

Keep replies short. State what the code does and why, or answer the question directly. Show the reply to the user before posting it.

### Step 5: Commit and Push

Skip this step if all comments were resolved with thread replies (no files changed).

- Stage only the files that were modified to address comments
- Create a single commit with a message like: `address PR review comments`
  - In the commit body, briefly list which comments were addressed
- Push to the current branch

### Step 6: Report

Summarize what was done:

- Which comments were addressed with code fixes, and how
- Which comments were answered with thread replies
- Which comments were skipped and why (if any)
- Link to the PR

## Notes

- If a comment requires a design decision or is ambiguous, ask the user rather than guessing
- If a comment is already addressed by existing code, reply in the thread to say so and move on
- Keep changes minimal and focused on what reviewers asked for
- Do not refactor or make unrelated changes while addressing comments
