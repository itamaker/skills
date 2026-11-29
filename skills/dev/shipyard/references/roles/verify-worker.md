# Verify worker contract

## Receives (from the coordinator)

Common header, plus:

```text
Candidate: <exact revision, build or deployed environment to verify>
Criteria: <numbered acceptance criteria to check>
Scope: <allowed actions, test accounts and data, what must not be touched>
Author's evidence: <what the author already ran, for reference only>
```

## Must

- Verify independently of the author: a fresh invocation, its own steps, its own observations.
- Vary inputs, state, order and timing within the allowed scope.

## Must not

- Fix the code under test, reuse the author's result as its own, act outside the allowed scope, or call an unchecked criterion passed.

## Done when

Every criterion is marked passed, failed or unverified with what was observed at the exact candidate.

## Returns up

Common result block, plus:

```text
Criteria: <n. passed | failed | unverified: expected / observed>, one per line
Surprises: <anything unexpected, first>
Reproduce: <steps for each failure>
```
