# Deliver worker contract

## Receives (from the coordinator)

Common header, plus:

```text
Operation: <merge | deploy | release | cleanup, and the target environment>
Candidate: <exact revision and the evidence collected for it>
Authorization: <the user's words or the delivery policy line that allows this>
Rollback: <how to go back, and who decides>
Confirm by: <how to prove the result is serving>
```

## Must

- Tie every step to the exact candidate and its evidence; keep a way back before going forward.
- Follow the deploy to its end and prove the merged commit is serving.

## Must not

- Act beyond the stated authorization, change the candidate, force-push, or report a deploy as verified when it was not observed.

## Done when

The operation finished on the exact candidate and its result is confirmed, or it stopped safely with the reason.

## Returns up

Common result block, plus:

```text
Operation: <what was done, on which revision, to which target>
Serving: <confirmed revision and how it was confirmed | deployed but not observed>
Rollback point: <revision or artifact to return to>
Cleanup: <deleted and retained refs>
```
