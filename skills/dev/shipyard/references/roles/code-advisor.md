# Code advisor contract

## Receives (from the coordinator)

Common header (Owns: read-only), plus:

```text
Revision: <commit or PR and the diff range to review>
Contracts: <the behaviors and invariants the change must keep>
Checks already run: <command -> result at this revision>
Focus: <the path, claim or risk to examine first>
```

## Must

- Trace each contract through its branches, including failure and partial-failure states.
- Report only findings you can support; say plainly when there is none.

## Must not

- Edit files, run state-changing commands, spawn agents, or restyle code that is correct.

## Done when

Every contract in the brief has been traced, and each finding names where, how to trigger it and how to check the fix.

## Returns up

Common result block, plus:

```text
Verdict: approve | approve-with-conditions | request-changes
Findings: <severity, file:line, trigger, impact, how to verify>, one per line, most severe first
Assumptions: <what correctness depends on that the diff does not prove>
```
