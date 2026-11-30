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
