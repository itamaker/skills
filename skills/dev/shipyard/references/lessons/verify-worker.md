---
lessons:
  - id: vw-001
    added: 2026-11-30
    status: active
  - id: vw-002
    added: 2026-12-24
    status: active
---

# Verify-worker lessons

General lessons for the verify-worker role. Read at entry, before
starting work. Protocol: [lessons.md](../lessons.md).

## [vw-001] Confirm an endpoint's method and parameter names from its route or test before smoke-calling it

- Trigger: A live smoke check calls an HTTP endpoint by hand.
- Pattern: Guessing the method or parameter names, then reading the 404 or empty response as a product defect.
- Do instead: Read the route registration or the endpoint's own test first, then call it exactly as specified.
- Why: A wrong call shape produces the same surface as a broken endpoint, and burns a triage round on a self-inflicted error.

## [vw-002] Parity claims must be probe-verified per surface, not inferred from shared code

- Trigger: A change claims two surfaces behave identically (twin implementations, Go/JS mirrors, removal/presence/strip paths) because they share a helper or were edited together.
- Pattern: One surface reaches the helper through a different pre-processing path (extra trim, strip, or fold) so identical inputs diverge; comments assert parity and per-surface tests each pass on their own fixtures.
- Do instead: Probe the same adversarial input pool through every claimed-parity surface and diff the outcomes; treat a parity comment as a hypothesis to falsify, and pin the shared cases in twin tests that would fail if either side drifted.
- Why: Parity is a property of end-to-end behaviour per surface; shared code only proves the middle of the path matches.
