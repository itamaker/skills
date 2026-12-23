---
lessons:
  - id: cos-001
    added: 2026-11-23
    status: active
  - id: cos-002
    added: 2026-11-30
    status: active
  - id: cos-003
    added: 2026-11-30
    status: active
  - id: cos-004
    added: 2026-12-24
    status: active
  - id: cos-005
    added: 2026-12-24
    status: active
---

# Chief-of-staff lessons

General lessons for the chief-of-staff role. Read at entry, before
starting work. Protocol: [lessons.md](../lessons.md).

## [cos-001] A round with no runnable lane is stated honestly, with trigger conditions

- Trigger: The scope sweep at round start finds no runnable lane.
- Pattern: Pressure to keep the round "productive" by inventing a lane — a wording tweak, re-running a check whose inputs have not changed, or a re-run of a blocked spike.
- Do instead: Record the checklist with each check's verdict and the trigger condition that would unblock the next lane, then close the round; do not ship a version bump for an empty round.
- Why: A padded lane consumes review, merge, and release cycles for no user value, and a checklist that claims "done" on fake work stops being trusted as a record of what is actually blocked.

## [cos-002] A watchdog that only checks the supervisor's unit state can report success while the worker is dead

- Trigger: A background worker is supervised by a watchdog whose only liveness check is the supervisor's unit state (e.g. `systemctl is-active`).
- Pattern: Treating repeated successful watchdog runs as proof the worker is alive.
- Do instead: Check the worker's own output freshness as well — the last log line time, the last cycle time in its state file. A unit can keep showing active for a while after its process is gone, and a watchdog that only asks the supervisor will report success through the whole blind window.
- Why: Green watchdog runs are not evidence the worker is working; they are evidence the supervisor answered. The blind window is discovered only when someone notices no new output for hours.

## [cos-003] A null field on a fresh install is the baseline until the fetch that populates it has run

- Trigger: A ship verification that checks a field populated by a fetch (for example a name field filled by a data refresh) on a freshly started runner.
- Pattern: Treating the null field as a regression — the bundled snapshot carries the base data, but the fetched fields only arrive with the refresh.
- Do instead: Run the fetch first (the manual refresh), then assert the field; record the pre-fetch null as the known baseline.
- Why: Failing the ship on a baseline null blocks a good release; asserting after the fetch checks the real behaviour.

## [cos-004] Twin lanes touching one function need a coordinator merge, then a full-suite integration gate

- Trigger: Two parallel lanes modify the same function or invariant (one bounds execution, the other coalesces calls into it), each green on its own branch.
- Pattern: The merge conflicts textually, and even after resolving, each lane's tests assume the other's old behaviour: a neighbour-case test now trips the other lane's new refusal, an invariant differential test contradicts the other lane's documented widening. Per-lane harness runs stay green; only the full suite on the merged tree catches it.
- Do instead: The coordinator merges by combining both invariants explicitly (state how the bounds compose), renames colliding test helpers, and treats the post-merge full suite as the integration gate. Fix stale tests to the new documented semantics with a comment naming the lane that changed them; never revert a reviewed lane to make an old test pass.
- Why: Parallel lanes are each correct against a stale base; integration correctness is a separate claim that only the merged tree can evidence.

## [cos-005] Recovering a dead coordinator's round starts from a worktree inventory, not the branch list

- Trigger: A coordinator dies mid-round; some lanes merged, some branches built, some work only as uncommitted changes in worker worktrees.
- Pattern: Branch lists miss uncommitted work entirely, and assuming built lanes were reviewed merges unreviewed code; assuming they were not discards finished work.
- Do instead: Inventory three sets separately -- merged commits, lane branches, dirty worktrees -- and treat every unmerged lane as unreviewed unless a recorded advisor verdict exists. Finish dirty worktrees as-is (commit, review, merge or drop-and-document) rather than rebuilding them.
- Why: Uncommitted work is invisible to every branch-based status check, and it is usually the majority of what a dead round leaves behind.
