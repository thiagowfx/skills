---
name: tradeoff
description: >-
  Analyze a decision's trade-offs: enumerate the options, weigh pros and cons against
  explicit criteria, and land on one recommendation, including go/no-go when the
  decision is whether to act at all. Use whenever the user says "/tradeoff",
  "trade-off", "pros and cons", "weigh the options", "A vs B", "should I do X or Y",
  "help me decide", "is it worth it", "go or no-go" about a direction or design (for
  merge risk of a specific PR, use safe), or faces a choice between approaches, tools,
  designs, vendors, or whether to do something at all. Read-only: the skill recommends;
  the user decides.
argument-hint: "[the decision, or the options to compare]"
---

Analyze this decision: $ARGUMENTS

Produce one recommendation. The skill recommends; the user decides. Read-only: change
nothing, run nothing mutating. For merge/deploy risk of a concrete PR or branch, defer
to `/safe` — this skill weighs directions, not diffs. For deep research before the
decision, defer to `/scout`; this skill starts from what is already known, checks cheap
facts, and names the rest as unknowns.

## 1. Frame the decision

Use the first that applies:

- The argument states a decision or options: use them.
- The session already discusses a choice (a design, a plan, a ticket with options): use it.
- Nothing resolvable: ask the user what the decision is.

Restate the decision in one sentence. State the constraints that bound it: deadline,
budget, who decides, what cannot change, what "done" means. List every stakeholder the
decision affects. A wrong frame makes the analysis worthless; when the frame is
ambiguous, confirm it with the user before going on.

## 2. Enumerate the options

List every viable option, including the ones the user did not name:

- **Do nothing / status quo** is always an option. It has pros (zero cost, zero risk of
  new breakage) and cons (the problem stays) like any other.
- **Defer** (decide later, with a trigger) is an option when information is missing.
- Options the user dismissed early: include them when the dismissal reason is weak or
  unstated.

Kill options that violate a hard constraint from section 1, and say which constraint
kills them. Two to five live options is the healthy range; more means the frame is too
wide.

## 3. Set the criteria

Derive the decision criteria from the context before scoring anything. Typical criteria:
cost, effort, risk, reversibility, blast radius, maintenance burden, time to value,
team fit, lock-in. Pick only the criteria that discriminate between these options; a
criterion on which all options tie is noise. State each criterion in one line. When the
user stated priorities ("cheap over fast", "reversible over perfect"), weight by them
and say so.

## 4. Analyze each option

For every live option:

- **Pros**: concrete, specific to this decision. "Widely used" is not a pro; "the team
  already runs it in three services" is.
- **Cons**: same standard. Name the failure mode, not the vibe.
- **Risks**: what breaks if this option turns out wrong, and how bad.
- **Reversibility**: one-way door or two-way door. Irreversible options need stronger
  evidence.

Verify cheap factual claims before using them: read the code, check the docs, run a
read-only command. State the source of each material claim (checked vs memory).
Unverifiable claims are unknowns, and unknowns go in the open questions, not in the
pros column.

Resolve unknowns in advance. Before you write an open question, ask: can I answer it
myself with a read-only check? Typical checks: measure a duration or size from logs,
build history or metrics; read the config, lockfile, or changelog; count usages in the
code; look up a price, limit, or version. If yes, run the check and move the answer
into the analysis, with its source. Do this especially for the unknown that would flip
the recommendation. Leave a question open only when it needs the user's judgment or
intent, or when the check is mutating, costly, or out of reach. For an unknown you
could not check, say what blocked the check, and give the exact command or query the
user can run.

## 5. Recommend

Pick one option. "It depends" is not a recommendation; pick under the stated criteria,
then say what would change the pick. The recommendation must follow from section 4, not
from preference. When two options tie, recommend the more reversible one and say that
is the tiebreaker.

## 6. Output

```markdown
## Recommendation: <option>

- **Why:** one or two sentences, tied to the top criterion.
- **What would flip this:** the specific fact or change that would make another option win.

### Decision

One-sentence restatement, constraints, and who decides.

### Options compared

| Option | Pros | Cons | Reversible? |
| --- | --- | --- | --- |

### Criteria

The criteria used, one line each, with weights when the user gave priorities.

### Risks of the recommended option

The 1-3 risks that survive the recommendation, one line each, with a mitigation each.

### Open questions

Unknowns the user must resolve. Each one is a question, not a guess. Only questions
that survived section 4: a question you could have answered with a read-only check does
not belong here.
```

Keep the recommendation block to four lines or fewer. A reader who stops there must
know the pick and the main reason. Omit empty sections except the recommendation and
the options table. Do not pad: three sharp cons beat ten vague ones.

## Next step

When the decision is made, offer the follow-up that matches, by name, without running
it: `/grill-me` to stress-test the chosen direction, `/plan` to turn it into an
implementation plan, or an ADR in the repo when the decision deserves a durable record.
