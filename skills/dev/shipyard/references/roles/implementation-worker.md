# Implementation worker contract

## Receives (from the coordinator)

Common header, plus:

```text
Milestone: <the one slice to implement now>
Behavior: <a concrete input and its expected result>
Checks to run: <selected tests and static checks, with why they cover the change>
Interfaces to keep: <contracts other code relies on>
UI: <yes/no; if yes, load Impeccable in your own session first>
```

## Must

- Work only in owned files and the assigned worktree; preserve other people's changes.
- Run only the related checks and affected consumers; send full-suite needs to the coordinator.
- Return conflicts, scope changes and unrelated baseline failures instead of working around them.

## Must not

- Start PMs or other workers, run the whole suite by default, merge, or publish beyond the authorization.

## Done when

The milestone's behavior works through the usual entry point, the selected checks pass at the returned revision, and the diff contains nothing outside the ticket.

## Returns up

Common result block, plus:

```text
Changed: <files, one line each, with what changed>
Behavior delivered: <what now works, in user terms>
Checks: <exact command -> pass/fail, one per line, and why they cover the change>
Integration notes: <interfaces touched, migrations, follow-ups>
```
