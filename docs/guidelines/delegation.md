# Delegation

How work is split between the main session and subagents, and which model each
piece runs on. `CLAUDE.md` § Delegation policy carries the short version.

The goal is fewer tokens at the same quality. Both halves of that matter: a
dispatch that returns a wrong or vague answer costs more than doing the work
inline, because the work gets redone.

## Where the saving actually comes from

Two separate savings, often confused:

1. **Context.** A subagent's tool output — every file it read, every grep that
   missed — never enters the main session's context. Only its final report does.
   This is the larger saving and it applies whatever model the subagent runs on.
2. **Price.** A cheaper model costs less per token for the same bulk work. This
   only happens if the model is actually set: subagents inherit the session
   model unless told otherwise.

Set the model explicitly on every dispatch — the `model` parameter of the
`Agent` tool (`haiku`, `sonnet`, `opus`, `fable`) overrides whatever the agent
definition says. Leaving it off on an Opus session means bulk grepping is being
billed at Opus rates.

A dispatch is not free. It re-reads files the main session may already have, and
a report has to be written and read. The threshold for when that trade is worth
making lives in `CLAUDE.md` § Delegation policy and is not restated here — two
copies of a number drift apart, and the one in the contract is the one an agent
has already read.

## Tiers

Start at the cheapest tier that can do the job. Escalating is a response to a
failed attempt, never an opening move.

| Model | Use for |
| --- | --- |
| `haiku` | Mechanical, verifiable, no judgement: locating a symbol, listing files matching a pattern, counting occurrences, extracting a known field, applying a rename that has already been decided |
| `sonnet` | The default for delegated work: mapping a directory, bulk reading across many files, tracing a call path, mechanical edits over a bounded scope, first-pass diff review |
| `opus` | Only after a cheaper tier came back wrong, empty, or plainly out of its depth — or for work that obviously needs elaborate reasoning from the start: architecture decisions, non-obvious debugging, cross-cutting design. Justify the choice in one line before spawning |
| `fable` | **Never on your own initiative.** When `opus` has also failed, stop, say what is stuck, and offer a `fable` dispatch. Only spawn it if the owner agrees in that turn. Agreement does not carry to the next dispatch |

Bulk work — reading, grepping, mapping, mechanical edits — belongs on the lower
tiers by default. If a task seems to need an expensive model to do bulk work, it
is usually the brief that is underspecified, not the model that is too small.
Tighten the brief and retry cheap before escalating.

Prefer the `cavecrew-*` agents where they fit — `cavecrew-investigator` to
locate, `cavecrew-builder` for a bounded one- or two-file edit,
`cavecrew-reviewer` for a diff — because their output is already compressed.
They carry no model of their own, so still pass `model` on the dispatch.

## Delegate

- Reading or grepping wide enough to cross the threshold in `CLAUDE.md`.
- "Where is X defined", "what calls Y", "map this directory".
- Mechanical edits with a decided shape, over a bounded scope.
- Any first pass whose useful output is a short list — findings, paths, a table.
- Independent pieces of work: spawn them in parallel, in a single message.

## Do inline

- Anything below that threshold, where you already know which files to open.
- Work that depends on this conversation's context — a subagent starts blind and
  re-deriving that context costs more than the work.
- The final verification of a claim about to be made to the owner. Never report
  a result as verified on a subagent's word alone; run the gate here.
- Irreversible operations: pushes, deletions, publishing, anything outward-facing.
- The decision the owner asked *you* for. Delegating the reading is fine;
  delegating the judgement is not.

## The dispatch prompt

Subagents inherit none of this repository's conventions. Every dispatch prompt,
and every follow-up `SendMessage`, restates them:

```
Style: caveman ultra, English. Ponytail ultra — laziest thing that works.
No narration, no preamble, no recap. Report the result, not the journey.

Return: <exact shape wanted — a path:line table, a list of findings, a diff
receipt>. Paths and line numbers only, never file bodies. Say plainly if you
could not find something rather than guessing.

Task: <the task>
Scope: <the files or directories in bounds>
```

The return contract is the part that earns the saving. "Summarise this
directory" comes back as prose nobody asked for; "return one line per public
function as `path:line — signature`" comes back usable. State what is out of
scope too — a subagent with a vague brief explores, and exploration is what was
being avoided.

## Reading the result

Relay what matters to the owner; the report itself is not shown to them. Treat
it as a claim, not a fact: if a subagent says a test passes or a symbol does not
exist, and something depends on it, check that here before repeating it.
