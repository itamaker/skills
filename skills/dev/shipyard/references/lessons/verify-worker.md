---
lessons:
  - id: vw-001
    added: 2026-11-30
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
