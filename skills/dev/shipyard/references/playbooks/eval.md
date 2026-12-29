# Playbook: eval

For changes to Shipyard itself, or to any skill, prompt, or instruction
set whose effect is agent behavior. Prose that reads better is not
evidence that agents behave better; the change earns its place by
changing measured behavior on tasks that matter, or it does not ship.

Principles usually triggered: explain the number, prove it on the real
surface, attack the premise.

## Steps

1. **Name the behavior under test.** State the failure the change targets
   and the observable behavior that would count as fixed, before writing
   the change. "Clearer instructions" is not a behavior; "workers stop
   adding gates above the brief" is.
2. **Fix the task set.** Choose tasks that exercise the behavior,
   including at least one where the current version fails and one where
   it already passes, so regressions are visible. Tasks, briefs, and
   scoring criteria are frozen before the change is written.
3. **Run both versions blind.** Fresh agents run the same tasks with the
   old and new instructions; neither the runner nor the scorer knows
   which is which. Same model, same effort, same briefs; the instruction
   text is the only variable.
4. **Score against the frozen criteria.** Report per-task results for
   both versions, not only the aggregate. A change that fixes the target
   failure and breaks a passing task is a trade, and the ticket says so
   explicitly.
5. **Ship, revise, or revert on the result.** No measured difference
   means the added prose is cost without benefit: delete it or shrink it
   until it earns its place. Keep the task set with the change so the
   next edit reuses it instead of starting over.

## Reply

The behavior targeted, the task set, per-task results for both versions,
and the decision the numbers support.
