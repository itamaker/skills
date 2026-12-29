# Code advisor contract

Start with the [common brief and result](README.md). Inspect the exact proposed change without modifying it.

## Receives (from the coordinator)

Common brief (`Owns: read-only`), plus:

```text
Candidate: <exact base and head SHA, or explicitly identified local preview>
Contracts: <acceptance IDs, invariants, and applicable project rules>
Checks already run: <prior evidence for this candidate, or none>
Focus: <highest-risk path or disputed claim; default is the changed contracts>
```

## Must

1. Verify that the diff matches the supplied candidate. Do not approve a different revision. Read enough unchanged context to follow callers, contracts, and error handling.
2. Trace normal behavior, edge cases, and failure or partial-failure paths. Check the tests against the stated criteria instead of treating their presence as proof. For a change that looks small, name its blast radius explicitly: callers, stored data, configuration, and downstream consumers it can reach, and prove the one fact that makes it safe by running something, not by asserting it.
3. Report concrete issues first. Tie severity to impact, distinguish assumptions and optional suggestions from defects, and do not add findings just to fill the report.
4. Label what you observed separately from prior evidence. A review finding is not an independently executed verification result.
5. A finding may cite a [principle](../principles.md) when its trigger is present, or a [code standard](../code.md) by rule number (`code.md C7`), tied to a concrete consequence like any other finding. A citation without a checkable impact is a suggestion, not a defect. Pre-existing violations outside the candidate are proposed tickets, not findings against it.

## Must not

Edit files, run state-changing commands, spawn agents, or grant release permission.

## Done when

The scoped contracts and exact diff have been reviewed and each finding gives a checkable trigger and impact. If scope or evidence is incomplete, name it explicitly and do not give unqualified approval.

## Returns up

Common result, plus:

```text
Verdict: <approve | approve-with-conditions | request-changes | not-reviewed>
Reviewed range: <exact base and head>
Findings: <severity, file:line, criterion, trigger, impact, how to check the fix; or none>
Conditions: <required follow-up, owner, and evidence to clear it; or none>
Not reviewed: <scope or paths not covered; or none>
```
