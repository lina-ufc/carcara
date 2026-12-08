# Plan Progress Format

Every plan set carries one `progress.md`. It is the file a session with no
memory of this work reads first, and the only place that answers **what is
done**. `records/` answers what happened; the plan files answer what was
intended.

This document defines the format. The obligation to keep it current is in
[`plan-workflow.md`](plan-workflow.md) § Plan and spec file layout.

## The rule in one line

**A task is not done until `progress.md` says so.** Update it after the task's
verification gate passes — never before, never in a batch at the end of the
session.

## Where it lives

- A plan **set** (`docs/superpowers/plans/YYYY-MM-DD-<slug>/`) keeps
  `progress.md` beside `README.md`. Create it with the set, not later.
- A **single-file plan** (`docs/superpowers/plans/YYYY-MM-DD-<slug>.md`) keeps
  its progress in a `## Progress` section at the foot of the plan file, using
  the same section shape as below. A separate file for one plan is overhead.

## The progress bar

Ten cells, `█` for done and `░` for not done, wrapped in square brackets,
inside backticks so proportional fonts cannot distort it:

```
`[███░░░░░░░]` 33% — 2 of 6 tasks.
```

Round the filled cells down: a bar is a floor, never a flattering round-up. A
plan that is not written yet has no honest total, so it carries an empty bar
`[░░░░░░░░░░]` and `—` for its task count. A bar over an invented total reads
as progress that does not exist.

## Required sections

### 1. Header

`# <Set name> — Implementation Progress`, then a **Last updated** line naming
the date, the branch, what is committed, and what is not yet merged. Then a
link to `README.md`.

### 2. How to update this file

Restate the contract in the file itself, so a session that opens only this file
still knows the rules. Six numbered points: update after the gate, move the
checkbox and append the SHA, update the plan's row, add a changelog line, say
so explicitly when a task is abandoned or deferred, never mark a plan complete
while a task is unchecked.

### 3. Summary

The overall bar, then one table row per plan:

```markdown
| Plan | Was | Progress | Tasks | Status |
| --- | --- | --- | --- | --- |
| 01 — home-monitored | 06 | `[███░░░░░░░]` | 2/6 | **In execution 2026-09-08** on `plan/01-home-monitored` |
| 02 — database-and-core-modules | 03 | `[░░░░░░░░░░]` | — | Not written. Written when 01 completes |
```

The `Was` column exists only in a set that renumbered a superseded set; drop it
otherwise. In this table the bar is the bar alone — no percentage, no words.
The `Tasks` and `Status` columns carry those.

### 4. One section per plan

Every **written** plan in the set gets its own section. An unwritten plan
carries no section — it lives only as its row in the summary table until it
is written:

```markdown
## Plan 01 — home-monitored

`[███░░░░░░░]` 33% — 2 of 6 tasks.

Branch `plan/01-home-monitored`, base `de2d451`.

- [x] **Task 1** — MapLegend — `7592e73`, review clean
- [x] **Task 2** — useBuildingsMap and its types — `d20353d`, review approved
- [ ] **Task 3** — BuildingMap
```

One checkbox per task, in plan order, each done task carrying its short SHA and
its review outcome. A task that was deferred or abandoned keeps its checkbox
unchecked and gains a reason on the same line — a silently skipped task reads
as an unstarted one.

Below the checklist, state plainly which verification actually ran. Per-task
suite runs are not the full gate: if the commands named as the verification gate
in `CLAUDE.md` § Project specifics have not run against the branch, say so, and
let no completion claim rest on them.

### 5. Inherited state

What the set starts from, so no plan re-derives it: the base commit, what
already ships, what is known broken.

### 6. Open owner actions

Anything waiting on a human, numbered, each saying what blocks and what does
not.

### 7. Changelog

Newest first, dated, one entry per meaningful change to the set — a plan
written, execution opened, a task completed, a ruling taken. Absolute dates
only; "yesterday" means nothing to the next session.

## What never goes in it

- Narrative logs of a task's execution. Those are `records/NN-<slug>-ledger.md`.
- Generated output of any kind.
- A completion claim whose verification has not run and been read.
