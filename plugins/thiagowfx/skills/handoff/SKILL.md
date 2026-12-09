---
name: handoff
description: Create a portable handoff document to copy and paste into another agent or harness to continue current work. Use when the user asks for a handoff, handover, continuation brief, or context transfer.
argument-hint: "What will the next session be used for?"
disable-model-invocation: true
source: https://github.com/mattpocock/skills (skills/productivity/handoff, MIT © Matt Pocock)
---

Write a self-contained handoff document for a fresh agent in any harness. The user will copy it from your reply and paste it into a new session, possibly in a different harness. The paste must work on its own: no references to "this session", "the conversation above", or any context outside the document.

Start the document with a one-line instruction to the receiving agent. Follow with the current working directory as an absolute path, then the harness session ID when available.

Retrieve the session ID from harness metadata before writing. Do not infer availability from conversation context.
In Pi, run `printf '%s\n' "$PI_SESSION_ID"` with Bash; Pi injects the current session ID into each Bash command.
If no harness session ID is available, omit the line. Never write a placeholder such as `unavailable`.

Use this structure:

```markdown
Continue the work described in this handoff. Read the referenced artifacts before you act.

PWD: `/absolute/path/to/current/workspace`
Session ID: `<harness session ID>`

# Handoff

## Goal

## Context

## Current state

## Decisions and findings

## Relevant artifacts

## Next task

## Validation
```

Include only context needed to continue: relevant decisions, findings, file paths, current status, verification completed or still needed, and a clear next task. If the user passed arguments, use them as the next-session goal; otherwise infer the goal from the conversation.

Do not duplicate content already captured in artifacts such as PRDs, plans, ADRs, issues, commits, or diffs. Reference those by absolute path or URL, and summarize the context needed to understand them.

One exception: an implementation plan produced in the conversation (for example by `/plan`) exists nowhere on disk.
Embed the full plan in the handoff under `## Decisions and findings` (or as its own `## Plan` section),
and make the `## Next task` instruct the receiving agent to run `/solve` to implement it.
A fresh session cannot see the conversation; a plan that is only referenced is a plan that is lost.

Redact sensitive information, including API keys, passwords, and personally identifiable information.

## Output

1. Save the document in the user's tries directory, following the tries layout: `~/Workspace/tries-ai/YYYY-MM-DD-handoff-<slug>/handoff.md`.
   The slug is a short lowercase description of the work (for example `fix-ssh-config`), inferred from the conversation or the user's arguments.
   Create the folder when it does not exist. When the folder already exists, extend the slug so it stays unique.
   Never save it in the current workspace: the file exists so the user can run `pbcopy < file` instead of selecting the code block with the mouse.
2. Verify the file exists on disk (for example `ls -l <path>`) before you mention the path. Never claim a file is saved unless you wrote it in this session and verified it. If you did not write a file, do not name a file path in your reply at all.
3. In your final response, print the complete document inside one fenced code block, so the user can copy it in one action. Use four backticks for the outer fence when the document contains code blocks.
4. After the code block, give the absolute path of the file. Nothing else.
5. When the handoff means this checkout is done (the work continues elsewhere, not here), suggest running `/burn` to delete the worktree and branch and end the session. Skip the suggestion when the user still needs this checkout.
