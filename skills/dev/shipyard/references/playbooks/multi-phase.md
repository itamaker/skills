# Playbook: multi-phase plan

For work that spans phases or stacked pull requests: a migration, a
rewrite, a feature too large for one reviewable change. The plan is a
dependency graph of verifiable units, not a document that ages.

Principles usually triggered: verifiable units, data shape first,
subtract before you add.

## Steps

1. **Draw the dependency graph first.** Nodes are phases, each ending
   in a checkable state; edges are real dependencies (shared interface,
   data migration, another repository's merge), not preferred order.
   Show the graph to the user before dispatch when the phases commit
   them to a direction.
2. **Sequence by risk.** The phase most likely to invalidate the plan
   goes early, while changing direction is cheap. Foundational shape
   decisions precede the phases that build on them.
3. **Each phase is a ticket.** Own lane, own playbook, own acceptance,
   own delivery boundary. A phase that cannot be accepted on its own
   is not a phase; split it or merge it.
4. **Stack only on real dependence.** A PR stacks on another only when
   it builds on its code. Independent phases branch from the trunk so
   they can land in any order and one stall does not block the rest.
5. **Re-plan on evidence.** When a phase's result changes the graph,
   update the graph in the ticket record and say what moved and why.
   The plan the user approved is the baseline; silent drift from it is
   a finding, not initiative.

## Reply

The graph, the phase order with its risk rationale, what each phase
proves, and the first phase ready to dispatch.
