# Playbook: visual parity

For making one implementation match another visually: a redesign, a
platform port, a component rewrite. Parity is measured, not eyeballed
once and declared.

Principles usually triggered: prove it on the real surface, verifiable
units, smallest change that solves it.

## Steps

1. **Fix the reference.** Name the source of truth (the existing UI, a
   design file, a screenshot set) and the states that matter: default,
   hover, focus, disabled, empty, loading, error, and the sizes and
   themes the product ships.
2. **Capture both sides identically.** Same content, same viewport,
   same fonts and data. A diff between different content proves
   nothing about the implementation.
3. **Diff, then classify.** Overlay or pixel-diff each state; classify
   every difference as defect, intentional change, or rendering noise
   (antialiasing, subpixel text). Intentional changes get the user's
   or design owner's explicit sign-off in the ticket.
4. **Fix in verifiable units.** Layout first, then spacing, then type,
   then color and detail; re-capture after each unit. Chasing a
   one-pixel offset before the layout settles wastes the loop.
5. **Leave a guard.** Screenshot tests for the captured states join the
   affected checks, with the noise threshold recorded. A parity claim
   without a re-runnable capture expires at the next change.

## Reply

States captured, differences found and their classification, what was
signed off as intentional, and the guard that now holds parity.
