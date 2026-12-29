# Playbook: hillclimb

For sustained improvement of one metric toward a target: latency, bundle
size, accuracy, cost per request. Unlike a single [perf](perf.md) ticket,
a hillclimb is a loop of hypotheses, each measured, each kept or
reverted on evidence, until the target is met or the ideas run out.

Principles usually triggered: explain the number, verifiable units,
attack the premise.

## Steps

1. **Fix the metric and the target.** One number, one workload, one
   target value, and the guardrail metrics that must not regress
   (correctness checks, memory, error rate). Record the baseline and
   its noise before the first change.
2. **Keep a hypothesis ledger.** Each attempt records: the hypothesis,
   the change, the measured result with its setup, and the verdict.
   The ledger lives in the ticket record so a resumed session does not
   retry dead ends.
3. **One variable per attempt.** Apply, measure with the identical
   setup, keep or revert. A kept attempt lands as its own commit with
   its before/after numbers in the message; a reverted attempt leaves
   only its ledger entry.
4. **Re-examine the limiter.** After each kept win, name what limits the
   metric now. When two attempts against the same limiter fail, the
   limiter model is wrong; re-profile instead of trying a third.
5. **Stop on evidence.** The climb ends when the target is met, when
   the remaining ideas cost more than the remaining gain, or when the
   budget the user set is spent. Report which, with the ledger.

## Reply

Baseline, target, final number with setup, the kept attempts with their
individual gains, guardrail status, and why the climb stopped.
