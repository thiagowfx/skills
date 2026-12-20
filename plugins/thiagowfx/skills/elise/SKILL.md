---
name: elise
description: Explain Like I'm a Senior Engineer — explain a technical finding, incident, root cause, or system in plain terms for a smart senior engineer or SRE who is unfamiliar with the specific domain or technology. Use whenever the user says "/elise", "elise", "/eli5", "eli5", "explain this simply", "explain in simpler terms", "explain like I'm new to this", "explain for a non-expert", "break this down for me", or wants a domain-specific explanation translated for a capable outsider. Not "dumb it down": the reader is a typical Senior Big Tech Software Engineer / SRE — smart and capable, just new to this domain.
---

Explain this in simpler terms: $ARGUMENTS

Re-explain the target (usually the findings of the current session, or the text the
user pastes) for a reader who is a strong senior engineer but does not know this
domain. The reader knows distributed systems, networking, operating systems, and
production operations in general. The reader does not know the specific technology:
not the jargon, not the internal mechanics, not the acronyms.

If no target is given, re-explain the main technical result of the current session.

## Rules

- **Respect the reader.** Do not dumb it down. Do not explain what a server, a
  deploy, a queue, or a replica is. Do explain the domain-specific mechanism:
  what a dead tuple is, what an xmin horizon is, what a replication slot does.
- **Define each term once, inline, at first use.** Keep the domain term in quotes
  or parentheses next to the plain-words meaning, e.g. `garbage ("dead tuples")`,
  `a marker that says "don't clean anything newer than this point"`. The reader
  should finish the text able to use the real terms.
- **Setup first.** Open with the shape of the system in one short paragraph: what
  components exist and what each one does, in the plainest correct terms. Only
  then walk the failure.
- **Walk the mechanism as a numbered chain.** Each step is one cause and one
  effect, in order: what happened, what that triggered, what that triggered. The
  reader should be able to replay the incident step by step.
- **State the impact concretely.** Use the real numbers from the investigation
  (latencies, counts, durations), not adjectives.
- **End with the one-sentence version.** One sentence a reader could paste into a
  status update. Then, when relevant, one short paragraph on why the fix or
  follow-up matters.
- **Stay accurate.** Every claim must already be established in the session or in
  the pasted source. Simplification selects and rewords; it never invents a new
  mechanism or a new analogy that changes the facts.
- **No idioms, no metaphors that carry the explanation.** A metaphor may decorate
  a point, but the plain mechanism must stand without it. Short sentences. One
  idea per sentence.
- **Keep it short.** The goal is a fast read, not a full document. A typical
  elise of an incident fits in one screen.

## Format

```markdown
# The simple version

**The setup.** <system shape in plain terms>

**The problem, in N parts.**

**1. <mechanism>.** ...

**2. <mechanism>.** ...

**What that did to the app.** <concrete impact with real numbers>

**How it ended.** <resolution, same plain style>

**The one-sentence version:** ...

**Why the fix matters:** <one short paragraph, when relevant>
```

Adapt the section names to the material (a system explainer needs no "How it
ended"), but keep the order: setup, mechanism chain, impact, resolution,
one-sentence summary.
