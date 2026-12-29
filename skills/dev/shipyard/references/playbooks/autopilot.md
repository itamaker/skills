# Playbook: autopilot

For running several independent pull requests to merge-ready, or to
merged when the delivery policy authorizes it, with one owner per PR.
Autopilot is continuous rounds with explicit per-PR ownership; it is
not a wider authorization.

Principles usually triggered: verifiable units, prove it on the real
surface, guard the context window.

## Steps

1. **Fix the queue and the boundary.** The PRs in scope, the delivery
   policy that governs landing, the budget, and the stop conditions
   are written into the ticket record before dispatch. Work outside
   the queue is proposed, not absorbed.
2. **One owner per PR.** Each PR has a single owner responsible for its
   state end to end: checks, review threads, conflicts, verdict.
   Owners do not edit each other's PRs; shared-interface collisions go
   to the coordinator.
3. **Verify every head fresh.** A PR reaching code-ready gets an
   independent verdict from someone who did not write it. Every later
   change to the patch, including conflict resolutions, gets a fresh
   check of the affected evidence; patch-id decides what survives.
4. **Land only inside the policy.** Where the policy authorizes
   merging, verified PRs land bottom-up per
   [land-stack.md](land-stack.md). Where it does not, autopilot stops
   at merge-ready and reports the queue state.
5. **Report by exception.** The user hears about blockers, decisions
   only they can make, and completions. Routine progress lives on the
   ticket board; a silent queue is a healthy queue, and a stalled PR
   is named with its owner and age.

## Reply

Queue state per PR, verdicts, what landed or is merge-ready, and every
item waiting on the user with its options.
