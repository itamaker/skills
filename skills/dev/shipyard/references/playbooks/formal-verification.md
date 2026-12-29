# Playbook: formal verification

For the cases tests cannot reach: races, retries, state machines,
parsers, and unsafe code where the failure needs a specific interleaving
or input shape that sampling will not find. One property, proven with
the tool that fits, kept recheckable on every change.

Principles usually triggered: prove it on the real surface, data shape
first, encode the lesson in structure.

## Steps

1. **State the property.** One sentence a user would care about: no two
   writers hold the lease, every retry terminates, the parser rejects
   what the grammar rejects. If the property cannot be stated, the work
   is an [investigation](investigation.md) first.
2. **Pick the smallest tool that fits.** For a finite state machine,
   start with the bundled checker: describe states, variables,
   transitions with guards and assignments, and invariants as JSON,
   then run `scripts/statechart.py SPEC.json`. It explores every
   reachable configuration and reports deadlocks, unreachable states,
   invariant violations with a shortest counterexample path, and
   nondeterministic choices; it is pure Python with no dependencies.
   Reach for a heavier model checker only when the property needs
   interleavings or unbounded data the finite model cannot express, a
   property-based test for input spaces, and a proof assistant only
   when the property is arithmetic or cryptographic. The tool's cost
   is part of the ticket.
3. **Model the boundary honestly.** The model covers the state and
   transitions the property quantifies over, with assumptions written
   down where the model abstracts the real system. An assumption that
   assumes the property is a finding against the model, not a proof.
4. **Run it against the candidate.** A counterexample is a bug report
   with a reproduction: it becomes a failing test or a fix in the same
   ticket. A pass records the tool, version, bounds, and assumptions
   beside the revision.
5. **Show the model when a human owns the behavior.** Render the state
   machine or proof structure as a diagram beside the model, generated
   from the same source, so the owner reviews what was actually checked
   rather than a description of it. A hand-drawn diagram that can drift
   from the model is decoration.
6. **Keep it recheckable.** The model and its runner live with the code,
   wired into the affected checks for changes that touch the modeled
   surface. When the code drifts from the model, the check fails and
   the ticket decides which side is wrong; silent drift voids the proof.

## Reply

The property, the tool and bounds, the assumptions, the result at the
exact revision, and what now rechecks it.
