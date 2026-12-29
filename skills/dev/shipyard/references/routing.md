# Routing: which setup fits

When the user asks how to run something under Shipyard, or a request
arrives without a shape, route it before dispatching: pick the lane by
risk, the playbook by task type, and the roles by what the lane requires.
Answer with the combination and one ready-to-use instruction, not a tour
of the whole skill.

## Lane by risk

| Signal | Lane |
| --- | --- |
| One repository, no shared interface or data model, small reviewable diff | Fast: coordinator does it, related checks, self-review |
| Everything else that is not high risk | Standard: workers as needed, one code review |
| Auth, payments, destructive or shared-data migration, security boundary, cross-repository contract, critical user journey | High risk: architecture review first, review panel, independent verification |

Unsure between two lanes: take the stricter one. A change that grows past
its lane moves up mid-round; the ticket records the move.

## Playbook by task type

| The task is | Playbook |
| --- | --- |
| A defect with a symptom | [Bug fix](playbooks/bug-fix.md) |
| A measured slowness or a number to defend | [Perf](playbooks/perf.md) |
| Behavior that does not exist yet, or changes | [Feature](playbooks/feature.md) |
| Restructuring with behavior held still | [Refactoring](playbooks/refactoring.md) |
| A question, no change wanted | [Investigation](playbooks/investigation.md) |
| Pausing or resuming in-flight work | [Session handoff](playbooks/session-handoff.md) |
| A contested approach worth parallel attempts | [Bakeoff](playbooks/bakeoff.md) |
| Editing Shipyard, a skill, or a prompt | [Eval](playbooks/eval.md) |
| A race, retry, or state-machine property | [Formal verification](playbooks/formal-verification.md) |
| One metric to improve over many attempts | [Hillclimb](playbooks/hillclimb.md) |
| A live symptom, no reproduction | [Runtime forensics](playbooks/runtime-forensics.md) |
| A profile or trace to diagnose | [Trace forensics](playbooks/trace-forensics.md) |
| UI that must match a reference | [Visual parity](playbooks/visual-parity.md) |
| An existing PR to drive to ready | [PR shepherd](playbooks/pr-shepherd.md) |
| A stack to land | [Land a stack](playbooks/land-stack.md) |
| Work spanning phases | [Multi-phase plan](playbooks/multi-phase.md) |
| Several independent PRs at once | [Autopilot](playbooks/autopilot.md) |
| None of these | No playbook; lane rules alone |

## Roles by lane

- Fast: coordinator only. Adding a worker to a fast-lane change needs a
  reason the handoff saves more than it costs.
- Standard: `implementation-worker` when delegation helps, `code-advisor`
  for the review, `visual-advisor` when UI judgment is material.
- High risk: `architecture-advisor` before the consequential decision,
  panel seats for review, a fresh `verify-worker` for independent
  verification, `ci-worker` only for pipeline failures,
  `deliver-worker` only for an authorized delegated delivery.

## Answering

Give the lane, the playbook, the roles, and the checks that will run,
each in one line with its reason, then the instruction the user can send
as-is. If a fact would change the routing (which repository, whether a
shared interface moves, what delivery is authorized), ask that one
question instead of guessing.
