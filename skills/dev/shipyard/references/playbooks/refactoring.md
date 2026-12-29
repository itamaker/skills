# Playbook: refactoring

For a behavior-preserving change to structure. The whole risk is changing
behavior by accident, so the playbook is mostly about proving that did not
happen.

Principles usually triggered: subtract before you add, smallest change
that solves it, test behavior not implementation, verifiable units.

## Steps

1. **Pin the current behavior.** Identify the checks that cover the area
   before editing. Where coverage is thin, add characterization tests for
   the observable behavior first, as their own unit, and confirm they pass
   on the unmodified code.
2. **State what will not change.** Name the interfaces, outputs, and
   error behavior that stay identical. Anything not on that list is either
   out of scope or turns this into a feature ticket.
3. **Delete before restructuring.** Remove dead code, redundant validation,
   and single-caller wrappers first; the restructure then moves less code.
   Move every caller to the new shape within this ticket and remove the
   superseded entry point, rather than keeping both alive.
4. **Move in verifiable units.** Each unit keeps the checks green and is
   separately reviewable. A unit that only passes because a later unit
   fixes it is not a unit.
5. **Prove equivalence.** Run the pinning checks from step 1 against the
   result, unchanged. A characterization test that had to be edited is
   evidence behavior moved; report it as such instead of absorbing it.

## Reply

What structure changed and why it is simpler, the behavior pinned and
re-proven, and anything deleted.
