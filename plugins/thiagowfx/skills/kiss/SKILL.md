---
name: kiss
description: Simplify code the KISS way — keep it simple, stupid. Cut the code in scope down to the simplest version that still works — delete dead code, collapse needless abstractions and one-implementation wrappers, remove speculative options, replace clever code with plain code. Runs inline, no agents, no ceremony. With no arguments, the scope is the entire codebase. Use when the user says "kiss", "/kiss", "keep it simple", "simplify", "make this simpler", "simplify this", "this is over-engineered", "too clever", "do we need all this", or wants code cut down to its simplest working form.
---

KISS: keep it simple, stupid. Take the code in scope and cut it down to the simplest
version that still works. Prefer deletion over addition, the plain version over the
clever one, and fewer concepts over more.

## Scope

No arguments: the scope is the entire codebase. When the user names files, functions, or
a directory, use that instead. Never widen the scope on your own beyond that.

## Process

Run inline. No agents, no workflows, no snapshots.

1. Read every file in scope, plus its callers. Understand what the code must do before
   cutting anything.
2. Look for cuts, in order of value:
   - Dead code: unused functions, parameters, branches, files.
   - Speculation: options, config knobs, and abstractions built for requirements that do
     not exist (YAGNI).
   - Indirection: wrappers, interfaces, and helper layers with exactly one implementation
     that add nothing.
   - Cleverness: dense one-liners, nested ternaries, and abstraction puzzles that a plain
     loop or `if` says better.
   - Duplication worth a helper — only when the same logic appears three times or more.
   - Noise comments: comments that repeat the code or are no longer true. Keep the ones
     that explain why. For a full comment purge, use `uncomment`.
3. Apply the cuts. Keep each change small and behavior-preserving, and follow the
   codebase's own conventions.

## Guardrails

- No behavior change. When the project has tests, run them after the cuts and report the
  result. When it has none, say so and show the final diff for review.
- Never remove public API or config that callers outside the scope still use. Check with
  `rg` before deleting.
- When in doubt, leave the code alone. A missed cut is cheap; a broken caller is not.

## Report

One line per cut: what was removed or simplified, and where. Then the test result, or the
diff when there are no tests. Keep the report as simple as the code.
