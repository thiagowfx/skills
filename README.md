# skills

Thiago's personal Gen-AI / Claude Code [skills](https://code.claude.com/docs/en/skills),
distributed as a native Claude Code [plugin marketplace](https://code.claude.com/docs/en/plugin-marketplaces).

## Install

```text
/plugin marketplace add thiagowfx/skills
/plugin install thiagowfx@thiagowfx
```

`/plugin marketplace update thiagowfx` to pull later changes.

### pi coding agent

[pi](https://pi.dev) has a native package manager that reads the same `SKILL.md` files
directly out of this repo (no duplication, same source of truth as the plugin above):

```bash
pi install git:github.com/thiagowfx/skills          # global (~/.pi/agent/settings.json)
pi install -l git:github.com/thiagowfx/skills        # project-local (.pi/settings.json)
pi update --extensions                               # pull later changes
```

The pi package also ships a small `quit` extension (`extensions/quit.ts`): its
`finish_and_exit` tool requests a graceful shutdown of pi, so skills like `/burn` can
end the session on their own at the end.

### Other agents (opencode, cursor...)

On any other agent, the same `SKILL.md`
files install via the cross-agent [`skills` CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add thiagowfx/skills          # all skills, into ./.claude/skills
npx skills add thiagowfx/skills -g       # global (~/.claude/skills)
npx skills add thiagowfx/skills -l       # list without installing
npx skills add thiagowfx/skills -s ship  # one skill
```

This copies plain `SKILL.md` files — without the plugin's `/thiagowfx:` namespacing
or versioned updates. Prefer the marketplace above on Claude Code.

## Typical flow

The skills form a chain for taking a problem to a merged PR. Each one suggests the next
at the end, by name, without running it:

1. `investigate` — find the root cause.
2. `plan` — design the fix, read-only, no changes made. Optional; skip when you want action.
3. `solve` — implement and verify the fix.
4. `ship` — commit and open the PR.
5. `pr-pass` — watch CI and fix failures until green.
6. `find-ready-prs` — find the PR once it is approved and ready to merge.

The wider map, with the satellite skills around the chain:

```mermaid
flowchart TD
  subgraph Research
    scout
    precedent
    incident
  end

  subgraph Planning
    plan
    grill-me
    tradeoff
  end

  subgraph Shipping["Ship"]
    ship
    safe
    verify
  end

  subgraph CI["CI / review"]
    pr-pass
    gha
    review
    address-pr-comments
  end

  subgraph Outputs
    standup
    evidence
    elise
    bloggify
    epubify
    slackify
    absorb
    obsidianlint
    dream
    extract-wisdom
  end

  subgraph Session
    catchup
    whats-next
    serendipity
    handoff <--> burn
  end

  incident --> investigate
  investigate --> plan
  scout --> plan
  precedent --> plan
  grill-me -.-> plan
  tradeoff -.-> plan
  plan --> solve --> ship --> pr-pass --> find-ready-prs
  safe -.-> ship
  verify -.-> ship
  gha -.-> pr-pass
  review -.-> ship
  review -.-> verify
  verify -.-> review
  verify -.-> review
  kiss -.-> ship
  uncomment -.-> ship
  ship --> address-pr-comments --> pr-pass
  find-ready-prs --> find-merged-prs --> standup
  Research -.-> absorb
  absorb -.-> obsidianlint
  absorb -.-> dream
  obsidianlint -.-> dream
  Research -.-> extract-wisdom
```

Solid arrows are the main chain; dotted arrows are side inputs. `apkbuild` stands alone.

## Skills

<!-- keep-sorted start skip_lines=2 -->
| Skill | Description |
| --- | --- |
| `absorb` | Gather session findings into the Obsidian second brain, each in its proper place. |
| `address-pr-comments` | Fetch PR review comments and resolve them via code fixes or thread replies. |
| `apkbuild` | Scaffold and iterate on an Alpine Linux APKBUILD for a new aport. |
| `bloggify` | Draft a blog post for perrotta.dev in the existing house style. |
| `burn` | Delete the current worktree (when not the main one) and its branch once the work is done, then end the session. |
| `catchup` | Refresh context on the current checkout — staging area, branch commits, the branch's PR (CI status, review comments open and resolved), and the `PROMPT.md` queue when present. |
| `dream` | Weekly consolidation of the Obsidian vault: absorb the sessions since the last dream, then merge duplicates, fix contradictions, and write one report. Started by hand or by the pi `dream` extension. |
| `elise` | Explain Like I'm a Staff Engineer: re-explain a finding, root cause, or system (the session's main result by default) in plain terms for a smart staff engineer new to the domain — setup first, mechanism as a numbered chain, jargon defined inline, one-sentence summary at the end. |
| `epubify` | Write an instructional, O'Reilly-style EPUB e-book — running example, tested listings, callouts, exercises — from session findings (the default source), a lesson, or markdown files, with a rebuildable build script. |
| `evidence` | Materialize claims into verifiable evidence — log/dashboard links, graphs, screenshots, exact commands — so a human can verify each one. |
| `extract-wisdom` | Extract knowledge from sources (Quip, wikis, Slack, web) into a named target (docs tree, wiki, README, ADRs), reorganized and fact-checked, with full coverage. |
| `find-merged-prs` | List your recently merged PRs, grouped per day and then per repo. Counterpart to `find-ready-prs`. |
| `find-ready-prs` | Find your open PRs that are ready to merge (approved, green, no conflicts) or that need your action (changes requested, review feedback) without merging them. |
| `gha` | Analyze a GitHub Actions failure and identify the root cause — the latest failed run on the current branch when no URL is given. |
| `grill-me` | Interview you relentlessly about a plan or design until shared understanding. |
| `handoff` | Compact the current conversation into a handoff document for another agent to pick up. |
| `incident` | Search Slack threads, ticket trackers, incident platforms, and docs for precedent of an issue before filing a new one or asking for support. |
| `investigate` | Relentlessly investigate a production/software/config issue (logs, metrics, traces, vague context; the session's problem context by default) until a verified root cause, with an honest confidence assessment. |
| `kiss` | Simplify code the KISS way: cut the code in scope (the whole codebase by default, or a named scope) down to the simplest version that still works — dead code, needless abstractions, speculative options, clever code made plain. Inline, no agents. |
| `obsidianlint` | Health-check the Obsidian vault: broken links, orphans, template drift, stale topics, contradictions; fix what is safe, propose the rest. |
| `plan` | Design the fix for an issue or ticket without changing anything: find it (from the branch name if not given), diagnose, and write a concrete, verifiable plan. Read-only counterpart to `solve`. |
| `pr-pass` | Push, wait for CI, fix failures, loop until all checks pass. |
| `precedent` | Search for prior art of a change or approach before building it — shipped work, reverted merges, rejected PRs, never-built designs, and stale drafts, with the reason each ended the way it did. |
| `reorient` | Recap the remaining steps of an in-progress multi-step plan, skipping completed steps. Counterpart to `stepwise`. |
| `review` | High-signal PR review: design, security, privacy, ergonomics, consistency, tests; strict on verification evidence. Audits evidence; hands proof-by-running to `verify`. |
| `safe` | Deep go/no-go assessment of whether a PR or branch is safe to merge — downtime, alert noise, blast radius, rollback, and no-op detection. |
| `scout` | Deep research across web, internal docs, chat, code, and notes; write a cited report for a decision or a one-pager. |
| `serendipity` | Answer "what's next?" / "anything else?" — unexpected, adjacent follow-ups mined from the session: loose ends, latent bugs, quick wins, deeper "why" questions. |
| `ship` | Commit changes (if any) and send a PR for review. |
| `slackify` | Format a message for pasting into the Slack composer: `*bold*`, bare-URL links, `@name` mentions, no markdown headings or tables. |
| `solve` | Solve an issue, bug, ticket, or task end-to-end: find it (from the branch name if not given), implement the fix, verify it, land it. Counterpart to `investigate`, which stops at a root cause. |
| `standup` | Build a standup summary from the Obsidian agent journal, GitHub activity, and Slack, grouped by theme, with an optional focus filter. |
| `stepwise` | Execute a task step by step, one step per turn, with a success check per step and the user confirming each step before the next. |
| `teach` | Teach a topic Socratically, one small step per turn, checking understanding before moving on. |
| `tradeoff` | Analyze a decision's trade-offs: enumerate options, weigh pros/cons against explicit criteria, and recommend one, including go/no-go on whether to act at all. |
| `uncomment` | Purge code comments that do not earn their place: delete tautologies and stale ones, turn excuses into issues and decisions into ADRs, then add a ratcheted lint rule. |
| `verify` | Prove a change works by exercising it — before/after runs, edge cases, adversarial and chaos attacks, cost and observability checks, formal methods, UI screenshots, a checklist for steps only you can run — and a verdict with a ready-to-paste Verification section. |
| `whats-next` | Pick and do the next impactful task for the repo (or the current directory, when not in a repo) — the next `PROMPT.md` queue item when present, else a forward-looking improvement that passes the "boss test". One item at a time; no refactoring for its own sake. |
<!-- keep-sorted end -->

## Layout

```text
.claude-plugin/marketplace.json   # marketplace manifest (Claude Code)
package.json                      # pi.dev package manifest, points at the same skills/ dir
plugins/thiagowfx/                # the "thiagowfx" plugin
  .claude-plugin/plugin.json      # plugin manifest
  skills/<name>/SKILL.md          # one dir per skill (auto-discovered)
```

## Credits

Inspired by [JuliusBrussee/skills](https://github.com/JuliusBrussee/skills).

`grill-me` and `handoff` are derived from [mattpocock/skills](https://github.com/mattpocock/skills)
(MIT © Matt Pocock). See [THIRD_PARTY.md](THIRD_PARTY.md).
