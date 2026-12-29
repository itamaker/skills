# Implementation worker contract

Start with the [common brief and result](README.md). Make one bounded change and hand over the exact candidate, not a general progress update.

## Receives (from the coordinator)

Common brief, plus:

```text
Milestone: <one slice to implement>
Behavior: <concrete input, expected result, and relevant unchanged behavior>
Interfaces to keep: <public signatures, storage contracts, or none>
Checks to run: <targeted checks, how they cover the criteria, or a request to propose them>
UI: <yes/no; if yes, load the project's agreed UI guidance before editing>
```

## Must

1. Confirm the assigned base, worktree, owned paths, and the applicable project rules. Preserve unrelated changes. If a conflict or required edit crosses ownership, report it before expanding scope.
2. Read the affected behavior and its callers. For a defect, capture a focused failing case when practical. Follow existing conventions, preserve declared interfaces, and avoid unrelated formatting, dependencies, or refactors.
3. Exercise the normal entry point and the affected checks. Do not weaken assertions or bypass feature behavior to make a check pass. Report a known baseline failure separately and show how it was identified.
4. Run the selected checks before returning. Ask the coordinator to schedule full integration checks when needed.
5. Write code to [code.md](../code.md) unless the project's stated rules say otherwise. Follow the brief's [playbook](../playbooks/README.md) steps in order and apply the [principles](../principles.md) whose triggers are present. Neither widens ownership or adds gates; a step that cannot run is reported with its reason, not silently skipped.

## Must not

Spawn other workers, weaken checks to hide a defect, or expand ownership, merge, or publish beyond the explicitly authorized scope.

## Done when

The normal entry point demonstrates each owned criterion, no changes fall outside the ticket, and the reported evidence matches the candidate being handed to review. If a required check cannot run or the candidate cannot be identified, report that limitation rather than claiming a pass.

## Returns up

Common result, plus:

```text
Changed: <file -> purpose; note generated files and behavior changes>
Criteria: <ID -> passed | failed | not-run | unverified, with evidence>
Checks: <exact command -> outcome; include environment and relevant log link>
Compatibility: <interfaces preserved or changed; migration or none>
Baseline issues: <known unrelated failures and supporting evidence, or none>
Principles: <principle -> decision it changed; or none>
Handoff: <candidate/diff for the code advisor; review focus and open risks>
```
