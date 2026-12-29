# Playbook: land a stack

For landing a stack of dependent pull requests. Each PR earns its own
independent verdict, and only the verified run from the bottom lands.
This playbook runs inside the delivery authorization the user gave; it
never extends it.

Principles usually triggered: verifiable units, prove it on the real
surface.

## Steps

1. **Verify each PR independently.** A verifier who did not write the
   code runs the change the way a user would, parent against head, and
   records a verdict per PR: pass, pass with notes, or fail. Green CI
   and bot approvals are inputs, not verdicts.
2. **Find the verified run.** Walk up from the lowest PR and stop at
   the first without a passing verdict. That run, rooted at the
   bottom, is what may land; everything above waits, however green.
3. **Confirm verdicts still describe the code.** Rebases move heads.
   Patch-id comparison decides whether a verdict survives a move;
   a changed patch needs a fresh verdict before it lands.
4. **Land bottom-up, one at a time.** Merge the lowest PR, read the
   result back from the forge (queued is not merged), retarget the
   next PR to the trunk, move its patch onto the merge result, and
   re-check its verdict before merging it. While the stack is landing,
   nobody else touches its branches or bases.
5. **Stop at the ceiling.** Extending past the verified run needs new
   verdicts; that is a new pass through step 1, reported as such.

## Reply

The verified run and its ceiling, each verdict and who produced it,
what landed with read-back confirmation, and what the next gap needs.
