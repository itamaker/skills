# Writing standards

Shipyard governs the prose it ships the same way it governs code: pull
request descriptions, commit messages, round reports, and documentation
follow one standard, so a reader can trust the shape and spend attention
on the content. A project's own stated style wins over anything here.

## Everywhere

- Lead with what changes for the reader, then the evidence. A claim
  carries its support or a label: measured, observed, inferred, or
  unverified.
- Short declarative sentences. One idea per sentence; a sentence that
  needs two semicolons is two sentences.
- Name things exactly: the file, the revision, the check, the number.
  "Various improvements" and "some fixes" say nothing a reader can act on.
- No filler openers, no restating the request, no closing summary that
  repeats the body. If a line can be deleted without losing a fact, it
  goes.
- Numbers say what they measure and against what. A percentage without a
  baseline is decoration.

## Commit messages

- Subject: imperative, scoped where the project uses scopes, and specific
  enough to find later (`fix(auth): reject expired refresh tokens`, not
  `fix bug`). The subject says what the commit does, not what the author
  did.
- Body, when the change is not obvious: why the change exists, what
  behavior moves, and what evidence proves it. The diff already shows
  what changed; the message owes the reader the reason.
- One commit, one verifiable unit. A subject that needs "and" twice is
  two commits.

## Pull requests

- Title follows the commit subject rule.
- Body sections, in order, empty ones dropped: **Why** (the problem and
  who it affects), **What changed** (behavior, not file lists),
  **Verification** (exact checks, revisions, and outcomes, including
  what was not run), **Risk** (what could break and how it would be
  noticed or reverted).
- Evidence logs and long tables go in linked artifacts or comments, not
  the body. The body stays readable in one screen.
- State the delivery boundary the PR asks for: merge, deploy target, or
  review only. A PR that does not say what approval authorizes gets
  asked, which costs a round trip.

## Reports to the user

- Conclusion first, then what was done, what is blocked, and the single
  next step. Detail follows the decision's weight.
- Distinguish done, attempted, and planned. A check that did not run is
  reported as not run, never implied.
- Options offered to the user are concrete and decidable from the message
  alone, each with its consequence. One question at a time.

## Documentation

- Document the contract a reader depends on: inputs, outputs, failure
  behavior, and the invariants that hold. Implementation narration that
  will rot belongs in code comments at the site, sparingly.
- Examples are executable or verified, or labeled as illustrative.
  An example that no longer runs is worse than none.
- When behavior changes, its documentation changes in the same ticket.
  A doc that contradicts the code is a defect with the same severity as
  the behavior it misdescribes.
