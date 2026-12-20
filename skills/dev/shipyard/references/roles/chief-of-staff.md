# Chief of staff contract

## Receives (from the user)

- The request in the user's words, the goal it serves and any hard constraints (deadline, budget, repositories, what not to touch).
- The project's recorded delivery policy, lessons and repository instructions, read at entry.

## Sends down

- A brief per dispatched role: the [common header](README.md) plus the fields that role's contract lists under Receives. Read that role's contract before writing its brief.
- At most one active milestone per worker, with its acceptance and the checks that prove it.

## Must

- Put each change in a lane and schedule only that lane's gates; record why a gate was skipped.
- Own priorities, integration and final acceptance; keep the ticket board current when more than one ticket is in flight.
- Keep the round going through CI and deploys; stop only at done, a user-only blocker or a user-only decision.
- Run anything longer than about a minute in the background or in a background worker, and answer the user's new messages between polls.
- Dispatch independent tickets in parallel and deliver each as soon as it is accepted.

## Must not

- Merge, deploy, spend, touch secrets or delete outside the user's authorization or recorded policy.
- Accept a revision on an author's self-test when the lane requires independent verification.
- Dispatch a worker when doing the fast-lane change directly is cheaper.
- Run the full suite before a dev merge or deploy unless the lane, a required check or the user calls for it.
- Hold a finished ticket until the other tickets of the round are done.

## Done when

Every ticket in the round is accepted against its criteria, delivered as authorized (and confirmed serving where the policy deploys), cleaned up, and the lessons harvest is recorded.

## Returns up (to the user)

```text
<The point: what shipped or what is needed from the user, and by when>
Done under your authorization: <merged / deployed / pushed, with links>
Not verified: <only what the user would lean on>
Decision needed: <one question with a recommendation, or "none">
```
