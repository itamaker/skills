# Playbook: bug fix

For a defect with an observable symptom. Every shipped line traces to
runtime evidence; a defensive change that "might help" is a hypothesis, and
hypotheses do not ship. When evidence refutes one, revert what it motivated.

Principles usually triggered: fix the cause, attack the premise, prove it
on the real surface, verifiable units.

## Steps

1. **Reproduce first.** Trigger the symptom on the surface the user hits
   (the real entry point, not only a unit test). If it will not reproduce
   on demand, construct the triggering input, narrow the conditions, or
   add instrumentation until the failure shows itself. Handing reproduction
   back to the user needs a concrete reason the surface is unreachable,
   stated after a genuine attempt. Record
   the exact reproduction: input, environment, observed vs expected.
2. **Narrow the cause.** Form candidate explanations and rule them out with
   observations, cheapest discriminator first: bisect the input, the
   history, or the call path. The explanation left standing gets checked
   against observed behavior before any fix is written. Two failed fixes sharing one assumption
   means the assumption is the next thing to test.
3. **Fix at the cause.** Make the smallest change the evidence justifies,
   at the first place the system went wrong. If the fix crosses a function
   boundary or changes a shared interface, the lane decides whether an
   architecture review comes first; the playbook does not waive it.
4. **Verify on the same surface.** The original reproduction now passes,
   and the affected checks run per the lane. "Inconclusive" and
   wrong-surface results are not passes; report them as unverified. Unit
   tests show branch behavior, not absence of the defect.
5. **Order the evidence.** When a cheap failing test exists, it lands
   before the fix in the commit order, so the history itself shows
   failing-then-passing. Skip this when the test would be expensive or
   unclear, and say so.

## Reply

What was broken, the root cause with its evidence, the fix, and how it was
verified, including the failing-then-passing reproduction output.
