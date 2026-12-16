# Core handoff example

This is a rehearsal with fictional IDs and observations, not a live test run, review, or publication. The goal is to show what the next role needs without replaying the previous conversation.

**Ticket R-17 (standard):** keep the first report intact when the exporter is called twice with the same name. The only writable files are `src/exporter.py` and `tests/test_exporter.py`. Follow the repo's `AGENTS.md`. The authorization is **Draft PR only**, limited to the assigned task branch in `example/reports`; it does not include merge or deploy.

Acceptance criteria stay fixed through the handoff:

1. A repeated export does not overwrite the original.
2. The second export returns its distinct filename.

| Role | What it gets | What it hands back |
| :--- | :--- | :--- |
| Implementation | Owned files, both criteria, existing exporter interface, scoped test | Exact candidate, changed files, targeted check output, and any baseline failure |
| Code review | Exact base/head and implementation evidence | Verdict for that range, findings or conditions, and anything not reviewed |
| Independent verification | Exact candidate and criteria, permission to use a fresh temporary directory only | Per-criterion expected/observed results and how the verifier worked independently |
| Delivery | Candidate, explicit Draft PR authorization, confirmed prerequisite evidence | Remote record for that exact head, or explicit blocker with no write |

## Example result sequence

The abbreviated display below shows the candidate and evidence that travel between roles. A real brief and report also carry the [common fields](README.md). Each check or approval below is illustrative.

```json
{
  "ticket": "R-17",
  "acceptance_ids": [1, 2],
  "authorization": {
    "operation": "draft-pr",
    "target": "example/reports:ticket/R-17"
  },
  "handoffs": [
    {
      "role": "implementation-worker",
      "result": "done",
      "revision": "1111111111111111111111111111111111111111",
      "environment": "local fixture",
      "evidence": "Targeted exporter tests passed: original bytes unchanged; second path differs."
    },
    {
      "role": "code-advisor",
      "result": "done",
      "revision": "1111111111111111111111111111111111111111",
      "environment": "source review",
      "verdict": "approve",
      "findings": []
    },
    {
      "role": "verify-worker",
      "result": "done",
      "revision": "1111111111111111111111111111111111111111",
      "environment": "fresh temporary directory",
      "independent": true,
      "criteria": [
        {"id": 1, "outcome": "passed", "expected": "same original bytes", "observed": "same bytes"},
        {"id": 2, "outcome": "passed", "expected": "different path", "observed": "second path differs"}
      ]
    },
    {
      "role": "deliver-worker",
      "result": "blocked",
      "revision": "2222222222222222222222222222222222222222",
      "environment": "example/reports:ticket/R-17",
      "operation": "draft-pr",
      "operation_state": "not attempted",
      "reason": "The branch moved after review and verification.",
      "next": "Coordinator must revalidate the new candidate before publication."
    }
  ]
}
```

In this example the scope and authorization did not change, but the evidence became stale when the candidate changed. Delivery stops before pushing. If the checked candidate is still current and the gates are satisfied, the worker can perform the authorized Draft PR operation and return the PR link and observed head. The authorization still does not allow merge or deploy.
