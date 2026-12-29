# Playbook: bakeoff

For a contested design or implementation approach where the options differ
enough that picking on argument alone is a coin flip. Two or three workers
build competing versions against the same acceptance criteria, and the
coordinator keeps the best parts. A bakeoff costs parallel work to buy
evidence; it is not the default way to write code.

Principles usually triggered: prototype the fork, data shape first,
smallest change that solves it, prove it on the real surface.

## When it applies

- Standard lane or above, and the fork is empirical: performance shape,
  API ergonomics, migration strategy, UI structure.
- The acceptance criteria can be stated before the attempts, so the
  comparison has a fixed bar. If the bar itself is the question, run an
  [investigation](investigation.md) first.
- Not for preference or product choices; those belong to the user, with
  the attempts as evidence if useful.

## Steps

1. **Fix the bar.** Write the acceptance criteria, the constraints every
   attempt must respect (owned paths, interfaces to keep, checks to run),
   and the comparison dimensions (correctness evidence, diff size,
   complexity added, measured numbers where relevant) before dispatch.
2. **Dispatch identical briefs.** Each worker gets the same objective,
   criteria, and constraints, in its own worktree, without seeing the
   other attempts. Vary the approach hint only when the point is to
   compare named approaches; say so in the ticket.
3. **Compare on evidence, not presentation.** Run the same checks against
   each attempt at its exact revision. A claim without a check result
   scores as unverified, however well argued.
4. **Keep, merge, or discard explicitly.** The coordinator records which
   attempt won on which dimension, what was taken from the others, and
   why the rest was discarded. The losing branches are deleted under the
   usual cleanup authorization; their evidence stays in the ticket.
5. **Land one candidate.** The merged result is a new candidate: it goes
   through the lane's normal review and verification. Winning a bakeoff
   is not acceptance.

## Reply

The options tried, the evidence per dimension, what was kept from each,
and the candidate that went forward to review.
