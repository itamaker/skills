# Playbooks

A lane sets how much ceremony a change pays. A playbook sets the order of
work for a kind of task, inside whatever lane the change is in. The two are
independent: a bug fix can be fast-lane or high-risk, and its playbook steps
are the same either way; the lane still decides workers, reviews, and
verification depth.

## Selecting one

At entry, the coordinator matches each ticket to at most one playbook and
names it in the brief (`Playbook:` in the
[common brief](../roles/README.md)). Copy the playbook's steps into the
ticket record and check them off as they complete; a skipped step records
why. Work that matches no playbook runs on the lane rules alone; do not
force a fit. For large, cross-cutting, or unattended work with no fit,
the coordinator designs a one-off playbook before dispatch: numbered
steps, the evidence each step produces, the stop conditions, and the
reply shape, written into the ticket record where a reviewer can audit
it. A one-off playbook that gets used twice is promoted into this
directory through the normal review path.

| Playbook | For |
| --- | --- |
| [Bug fix](bug-fix.md) | A defect with an observable symptom: reproduce, root-cause, fix, verify. |
| [Perf](perf.md) | A measured slowness: baseline first, improve against it, explain the number. |
| [Feature](feature.md) | Behavior that does not exist yet, or changes to existing behavior. |
| [Refactoring](refactoring.md) | Restructuring code while its observable behavior stays put. |
| [Investigation](investigation.md) | Answering a question about the system without changing it. |
| [Session handoff](session-handoff.md) | Pausing in-flight work cleanly, or resuming another agent's. |
| [Bakeoff](bakeoff.md) | A contested approach: parallel attempts against one bar, keep the best parts. |
| [Eval](eval.md) | Changing a skill or prompt: measure the behavior change blinded, or revert. |
| [Formal verification](formal-verification.md) | A property tests cannot reach: races, retries, state machines, parsers. |
| [Hillclimb](hillclimb.md) | Sustained improvement of one metric toward a target. |
| [Runtime forensics](runtime-forensics.md) | A live symptom with no reproduction yet. |
| [Trace forensics](trace-forensics.md) | Diagnosing from a captured profile or trace. |
| [Visual parity](visual-parity.md) | Making one implementation match another visually. |
| [PR shepherd](pr-shepherd.md) | Driving an existing PR or stack to merge-ready. |
| [Land a stack](land-stack.md) | Landing dependent PRs, verified run first. |
| [Multi-phase plan](multi-phase.md) | Work spanning phases or stacked PRs. |
| [Autopilot](autopilot.md) | Several independent PRs, one owner each, to merge-ready or merged. |

## Rules every playbook inherits

- A playbook never widens scope, ownership, or delivery authorization, and
  never adds a gate the lane did not require. Where a step and the lane
  disagree, the stricter verification wins and the conflict is recorded.
- Steps that produce evidence follow
  [verification.md](../verification.md): exact revision, exact command or
  observation, result. A step is done when its evidence exists, not when
  the work was attempted.
- Each playbook names the [principles](../principles.md) its steps usually
  trigger. Workers report the ones that changed a decision; the rest stay
  silent.
- The reply shape at the end of each playbook is what the coordinator
  reports to the user for that ticket, in the round summary.
