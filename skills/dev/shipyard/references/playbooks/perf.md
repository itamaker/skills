# Playbook: perf

For a measured slowness, or a change whose justification is a number. No
baseline, no perf claim: an improvement measured against nothing is a
rewrite with extra confidence.

Principles usually triggered: explain the number, prove it on the real
surface, smallest change that solves it.

## Steps

1. **State the claim.** Name the metric, the workload, and the target
   before touching code: what is slow, for whom, by how much it must
   improve to matter. If nobody can state the target, this is an
   investigation, not a perf ticket.
2. **Measure the baseline.** Capture the number on the current revision
   with the real workload, repeated enough to know the noise. Record
   environment, input, and what limits the metric today (CPU, allocation,
   I/O waits, lock contention, round trips). A profile beats a guess about
   where the time goes.
3. **Change one thing.** Each candidate change is its own verifiable unit:
   apply, re-measure with the identical setup, keep or revert on the
   result. Stacking unmeasured changes makes the final number
   unattributable.
4. **Explain the number.** Before reporting, rule out the measurement
   capturing something else: warm caches, a smaller input, a skipped code
   path, a different build. Report the limiter after the change, not only
   the delta; end-to-end effect matters more than the microbenchmark.
5. **Guard the win.** Where a cheap check can hold the improvement (a
   benchmark in CI, an allocation budget, a query-count assertion), add it
   in the same ticket; where it cannot, record the baseline and setup so
   the next regression is measurable.

## Reply

Baseline and result with their setup, what limited the metric before and
after, and what now guards the improvement.
