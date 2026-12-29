# Code standards

Shipyard governs how code is written, not only who writes it and how it is
accepted. This file is the default standard for every lane. A project's own
stated rules, formatter, and linter win over anything here; where the
project is silent, this file decides, so workers do not improvise style per
ticket and reviewers do not relitigate taste per diff.

Language-specific extensions live in [code-languages.md](code-languages.md).

Rules are numbered so a review finding can cite one (`code.md C7`) instead
of arguing from preference. A citation still needs a concrete consequence
in the diff at hand; a rule with no consequence here is a suggestion.

## Shape

- **C1. Match the surrounding code.** Naming, layout, error style, and test
  style follow the file and package being edited, even when a different
  style is preferred in the abstract. Consistency inside a codebase beats
  any rule below.
- **C2. One job per function and file.** A function that needs "and" to
  describe it, or a file whose contents share no theme, gets split at the
  seam the description already names. Length alone is not the trigger;
  mixed responsibility is.
- **C3. Names carry the domain.** A name says what the thing is in the
  problem's terms, not how it is implemented or that it is temporary.
  Abbreviations only where the codebase already uses them. A boolean reads
  as a claim (`isReady`, `hasAccess`), not a noun.
- **C4. Illegal states stay unrepresentable.** Prefer types and
  constructors that make invalid combinations impossible to build over
  runtime checks repeated at every use. Parse untrusted input once, at the
  boundary, into a trusted shape.

## Logic

- **C5. No speculative generality.** No parameter, interface, hook, or
  configuration knob without a present caller that needs it. The second
  real use case earns the abstraction; the first one earns a direct
  implementation.
- **C6. Errors are handled or propagated, never swallowed.** Every error
  path either recovers with a stated behavior, adds context and propagates,
  or fails loudly. An empty handler, a discarded error, or a fallback that
  hides a defect is a finding. Fallbacks for genuinely optional behavior
  say so at the site.
- **C7. Guard at boundaries, trust the interior.** Validation lives where
  untrusted data enters. Interior code does not re-check what its types
  and callers already guarantee; repeated defensive checks are deleted,
  not extended.
- **C8. State has one owner.** Shared mutable state names its owner and
  its synchronization. Prefer eliminating the sharing (pass values, split
  the state) over adding locks around it.
- **C9. Idempotent where retries exist.** Commands, handlers, and lifecycle
  steps that can run twice converge to the same end state. Where they
  cannot, the non-idempotency is documented at the entry point.

## Comments and documentation

- **C10. Comments explain why, not what.** A comment earns its place by
  recording a constraint, a rejected alternative, or a non-obvious
  consequence. Restating the code, narrating the change, or addressing the
  reviewer belongs in the commit message, not the source.
- **C11. Public surfaces are documented.** Exported functions, types, CLI
  flags, and configuration keys state their contract: inputs, outputs,
  failure behavior, and any ownership or lifetime rule. Internal helpers
  need this only when their contract is not obvious from the signature.

## Tests

- **C12. Tests assert observable behavior.** A test names the behavior it
  pins and fails when that behavior breaks. Asserting internal call
  sequences, private state, or implementation details is a finding unless
  the sequence itself is the contract.
- **C13. Tests are hermetic.** No test depends on the network, wall-clock
  time, machine state, or another test's leftovers. External systems are
  faked at the boundary the code already has; a missing seam gets the
  smallest seam added, in the same ticket.
- **C14. A bug fix carries its regression test** when a cheap local test
  path exists, written to fail before the fix. When none exists, the
  ticket records why and what evidence stands in for it.

## Diff hygiene

- **C15. The diff contains only the ticket.** No unrelated formatting,
  renames, dependency bumps, or drive-by refactors. Mechanical changes a
  tool made (formatter, code generator) are separated from hand-written
  changes where the host allows, and generated files are never edited by
  hand.
- **C16. Dependencies are earned.** A new dependency needs a stated reason
  the standard library or existing dependencies cannot meet, and its
  maintenance and license cost is part of the ticket. Removing a
  dependency is preferred over adding one.
- **C17. Dead code is deleted, not parked.** Code the change obsoletes is
  removed in the same ticket, including its tests and documentation.
  Commented-out code and "keep for later" branches do not ship; version
  control is the archive.
- **C18. No secrets or private data in code or tests.** Credentials,
  tokens, and real user data never enter source, fixtures, or logs.
  Test data is synthetic and obviously so.

## Enforcement

- The project's formatter and linter run as part of the affected checks;
  a clean run is table stakes, not evidence of quality.
- Where a rule can be checked mechanically in a project (a lint, a type, a
  script), encode it there and delete the prose reliance; see
  [principles.md](principles.md) on encoding lessons in structure.
- `implementation-worker` reads this file before the first edit of a
  ticket. `code-advisor` cites rule numbers in findings. Neither role
  expands the ticket to fix pre-existing violations outside the owned
  paths; those become proposed tickets.
