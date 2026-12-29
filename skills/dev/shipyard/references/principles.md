# Engineering principles

Lanes decide how much ceremony a change pays; playbooks decide the order of
work for a task type; principles decide the judgment calls inside the work.
They are defaults, not gates: a principle never adds a check, a review round,
or an authorization the lane did not already require, and a project rule the
user stated wins over a principle.

Apply a principle only when its trigger is present. When one changes a
decision, name it in the result (`Principles:` in the role contract) with the
choice it changed, so the coordinator can audit the judgment instead of
re-deriving it. Citing a principle that changed nothing is noise; leave it
out.

## The principles

- **Smallest change that solves it.** Trigger: sizing a diff, adding an
  abstraction, threading a new signal through layers. Bias toward deletion
  and the narrowest edit that meets the acceptance criteria. A helper with
  one caller, a config knob nobody set, and a layer that only forwards are
  costs the next reader pays; add them only when a second real caller or a
  named requirement exists.
- **Data shape first.** Trigger: writing logic that branches on the same
  shape in several places, or crossing a function boundary. Settle the core
  types and who owns shared state before the logic; encode the domain in a
  explicit structure (a state table, a typed model, a registry) rather
  than conditionals repeated at every call site. When the shape is right, the downstream code is mostly
  obvious.
- **Subtract before you add.** Trigger: sequencing an addition, refactor, or
  rewrite. Remove the dead code, redundant validation, and stale references
  first, then build on the smaller base. Deleting first also shrinks the
  surface the new code must stay compatible with.
- **Fix the cause, not the symptom.** Trigger: debugging. Follow the
  failure upstream to where the bad state was created and repair it at
  that point. Defensive checks earn their place when the input they reject
  can genuinely occur; one that quietly absorbs a state the program should
  never reach just postpones the next failure.
- **Attack the premise.** Trigger: two or more fixes that share one
  assumption have failed the same check. Stop writing fixes that assume it.
  Write the assumption down and test it directly; the failure is evidence
  about the premise, not about the last fix.
- **Prove it on the real surface.** Trigger: declaring work done. Verify
  against the thing the user will actually use: invoke the entry point,
  observe the output, read the diff. Compilation succeeding, a green unit
  test, or the worker's assurance are stand-ins, and stand-ins are how
  broken work gets accepted. This
  is the principle form of the evidence rules in
  [verification.md](verification.md).
- **Test behavior, not implementation.** Trigger: adding or revising a
  test. Pin down what callers can see from outside. Such a test breaks
  exactly when the contract breaks and survives internal rearrangement. A test
  that must be edited for every refactor is testing the implementation.
- **Explain the number.** Trigger: reporting or acting on a measured value
  (speedup, regression, latency, eval result). Say what limits it and rule
  out that the measurement captured something other than the change: cache
  state, a different code path, a smaller input. An unexplained number is
  an anecdote.
- **Boundary discipline.** Trigger: wiring validation, error handling, or an
  external adapter. Concentrate guards where untrusted data enters (CLI,
  config, network, external APIs), parse into trusted types there, and keep
  the interior free of repeated defensive checks.
- **Verifiable units.** Trigger: multi-step work (sweeps, migrations, a run
  of similar edits) and ordering commits. Slice it so every slice can be
  checked on its own, confirm each slice before starting the following
  one, and arrange the commits so a reviewer can follow the proof. A failing test
  lands before the fix it justifies when that is cheap.
- **Prototype the fork.** Trigger: a design or behavior choice that running
  something small can settle. Build the throwaway version and observe,
  instead of asking the user or debating in the abstract. Product and
  preference choices still belong to the user; empirical forks do not.
- **Encode the lesson in structure.** Trigger: writing the same instruction
  a second time, in a brief, a lesson, or a review comment. Prefer a lint, a
  type, a script check, or a contract field over more prose; text is the
  last resort because nothing enforces it. Lessons that survive this test
  follow [lessons.md](lessons.md).

## How roles use them

- The coordinator names the playbook in the brief; the playbook names the
  principles its steps usually trigger. The coordinator does not paste
  principle text into briefs.
- `implementation-worker` reads this file when the brief names a playbook or
  the change crosses a function boundary, and reports the principles that
  changed a decision.
- `code-advisor` may cite a principle in a finding, tied to a concrete
  trigger and impact like any other finding. A principle citation without a
  checkable consequence is a suggestion, not a defect.
- A fast-lane change applies the principles silently; it records them only
  when one changed the shape of the change.
