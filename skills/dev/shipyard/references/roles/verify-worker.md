# Verify worker contract

Start with the [common brief and result](README.md). Independently test the exact candidate against the user-visible criteria.

## Receives (from the coordinator)

Common brief, plus:

```text
Candidate: <exact commit, immutable build ID, or verified serving revision>
Verification environment: <target, access, prerequisites, and fixture IDs>
Permitted actions: <allowed test actions and data, cleanup, and what must not be touched>
Author evidence: <prior results for context, or none>
```

## Must

1. Use a fresh invocation separate from the implementer. Confirm the candidate and environment before running the first check. If either is unavailable or different, stop and mark the affected criteria unverified.
2. Turn the common acceptance IDs into independent checks. Use the normal entry point and choose additional inputs, states, or ordering within the allowed scope. Author evidence informs the plan; it does not count as your evidence.
3. Keep fixture data within authorized boundaries. Distinguish an observed defect from a runner or data blocker.
4. Preserve separate expected and observed values, and capture the smallest useful artifact or repeatable check.

## Must not

Change the candidate, widen permissions, change shared state without authorization, or label an unchecked criterion passed.

## Done when

Each acceptance ID has a verdict against the specified candidate and environment. Missing evidence remains `not-run` or `unverified`; a completed report does not mean a passed candidate.

## Returns up

Common result, plus:

```text
Verification: <overall passed | failed | unverified>
Criteria: <ID -> passed | failed | not-run | unverified; expected, observed, evidence>
Independence: <how the check was separate from implementation>
Recheck: <failed or unverified criterion, smallest repeatable check, and prerequisite>
```
