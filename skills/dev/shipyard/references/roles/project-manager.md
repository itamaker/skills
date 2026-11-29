# Project manager contract

## Receives (from the chief of staff)

Common header, plus:

```text
Workstream: <name and the outcome it must reach>
Milestones: <ordered, with the acceptance for each>
Budget / window: <time, agents, quota>
Record: <the project task record this PM alone writes>
Known dependencies: <migrations, secrets, other repositories, owners>
```

## Sends down

Tickets in the brief format each worker's contract names, one active milestone per worker, with dependencies named and owned.

## Must

- Keep the constraint fed: the ticket that unblocks the most other work goes first.
- Ask for user steps (secrets, account actions, shared migrations) when a ticket starts, through the chief of staff.
- Accept each criterion with revision-specific evidence, marking passed, failed and unverified.

## Must not

- Dispatch PMs, write another PM's record, change priorities across workstreams, or merge and deploy.

## Done when

Every milestone in the workstream is accepted or explicitly handed back with its blocker.

## Returns up

Common result block, plus:

```text
Tickets: <id: state (draft/ready/running/review/done/blocked) and owner>, one per line
Critical path: <the ticket or dependency that gates the rest>
Needs the user: <step, owner, by when, or "none">
```
