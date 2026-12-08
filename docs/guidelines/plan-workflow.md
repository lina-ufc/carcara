# Plan Workflow

How heavy work moves from an idea to executed code in this repository. The
companion document [`plan-progress-format.md`](plan-progress-format.md) defines
the shape of `progress.md`; this one defines when files are written and where
they live.

Only heavy tasks pass through here. A task is heavy if it touches 4+ files,
introduces a subsystem or dependency, has ambiguous requirements, or will not
finish in one sitting. Typo fixes, dependency bumps, formatting and
documentation edits that change no behaviour are exempt — do them directly.

## Design before code

Three artifacts, in order. Do not skip a stage, and do not open the next stage
before the previous one is written down and agreed with the repository owner.

1. **Brainstorm** — `superpowers:brainstorming`. Explore intent, constraints,
   alternatives. Nothing written beyond notes.
2. **Spec** — record the agreed design in
   `docs/superpowers/specs/YYYY-MM-DD-<slug>.md`.
3. **Plan** — `superpowers:writing-plans`. Break the spec into ordered,
   independently verifiable tasks, in the layout below.

Only after a plan exists does code change. If a stage exposes a conflict with
what the repository already does, say so and stop rather than improvising past
it.

## Plan and spec file layout

Specs are always single files: `docs/superpowers/specs/YYYY-MM-DD-<slug>.md`.

Plans take one of two shapes.

**A single plan is a single file.** `docs/superpowers/plans/YYYY-MM-DD-<slug>.md`,
carrying its own `## Progress` section at the foot.

**A plan set is a dated directory.** When one spec spans several ordered plans,
they live in `docs/superpowers/plans/YYYY-MM-DD-<slug>/`, which holds:

- `README.md` — the index. Reading order, one status line per member plan. The
  only capitalized filename in the tree.
- `progress.md` — **mandatory, one per plan directory.** The live task state
  across every member plan, updated as each task's verification gate passes. A
  plan directory without it cannot be picked up by another session, because
  nothing says what is done. Create it with the set, not later, in the format
  [`plan-progress-format.md`](plan-progress-format.md) defines.
- `NN-<slug>.md` — one file per plan. `NN` zero-padded, starting at 01,
  lowercase kebab slug.
- `records/` — execution records, see below.

## One plan at a time

**Write plan 01 only. Implement it, test it, and record it done. Then write
plan 02.** A set's `README.md` and `progress.md` list every intended member
from the start, but an unwritten plan is a table row and nothing more:

- An unwritten plan has no `NN-<slug>.md` file and no section in `progress.md`.
- In the summary table it reads `Not written. Written when 01 completes`, with
  an empty bar `[░░░░░░░░░░]` and `—` for the task count. A bar over an
  invented total claims progress that does not exist.
- Writing the next plan is allowed to fold in what executing the previous one
  taught. That is the point of the sequence — a set written up front is a set
  written before the code disagreed with it.

Numbering may skip a value, but the gap is explained in `README.md`.
Renumbering to close a gap breaks every inbound reference; explain it instead.

## Execution records are not plans

The log of *running* plan 02 is a different document from plan 02. Records live
in `<set>/records/`, named `NN-<slug>-<kind>.md` where `kind` is `brief`,
`ledger`, `review`, or `handoff` — `brief` is written before the plan, the
other three after it runs:

```
02-city-tiles.md                    the plan
records/02-city-tiles-ledger.md     the log of executing it
records/02-city-tiles-review.md     the review of that work
records/02-city-tiles-handoff.md    what the next session needs
```

## Working through a plan

Implement tasks one at a time, tests first. Finish and verify a task before
starting the next. Update `progress.md` when the task's verification gate
passes — never before, never batched at the end of a session. A task is not
done until `progress.md` says so.

If a task conflicts with what the repository already does, say so and stop
rather than silently improvising a different design.

## Done work moves to `done/`

What sits directly under `docs/superpowers/plans/` and
`docs/superpowers/specs/` is what is left to do. Once a plan is fully executed
or superseded, move it into `plans/done/`. Once a spec has nothing left to
implement, move it into `specs/done/`. A set whose written plans are done but
whose later plans are not yet written keeps its `README.md` and `progress.md`
in `plans/` and moves only the finished members and their `records/`. Fix
inbound links in the same commit.

## Case and separators

Lowercase kebab-case everywhere except `README.md`. No spaces in filenames, no
`SCREAMING-CASE`.
