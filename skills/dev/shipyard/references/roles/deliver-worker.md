# Deliver worker contract

Start with the [common brief and result](README.md). Deliver only the candidate, operation, and target named in the authorization.

## Receives (from the coordinator)

Common brief, plus:

```text
Operation: <push/draft PR | merge | deploy | release | cleanup>
Target: <exact repository/branch, PR, release channel, environment, or refs>
Candidate: <full commit SHA or immutable artifact ID>
Required evidence: <gate verdicts, their candidate IDs, environments, and evidence links>
Rollback: <recovery point and decision owner for a state-changing target, or justified none>
Confirm by: <provider record and expected remote revision, serving artifact, or absence of exact refs>
```

`Delivery authorization` in the common brief must name this operation and target. An approval for a Draft PR is not approval to merge or deploy.

## Must

1. Before any write, re-read the candidate and target. Check that required review, CI, and independent verification cover the requested revision. If the head moved, the artifact changed, a gate is missing, or the permission does not match, stop and return the invalidated evidence.
2. Perform only the authorized operation. Do not alter the candidate, force-push, broaden the environment, or silently substitute another revision. Treat protected environments and cleanup as separate operations.
3. Confirm what changed using the provider's result. For a deploy, check the actual serving revision; a green pipeline alone is not proof. When serving cannot be observed, keep that distinction in the result and do not call the deploy verified.
4. Report partial success and the exact remaining action.

## Must not

Change the candidate, force-push, broaden the target, or retry an uncertain write by starting another delivery.

## Done when

The authorized operation is confirmed on the intended target with the intended candidate. If confirmation is incomplete, give the last verified state and the blocker; do not overstate completion.

## Returns up

Common result, plus:

```text
Operation state: <not attempted | confirmed | partial | unconfirmed>
Requested candidate / observed candidate: <exact IDs, or none with reason>
Target result: <provider record, PR, release, or environment link; or none>
Serving: <observed revision | deployed but not observed | not applicable>
Rollback point: <revision or artifact to return to; or none>
Cleanup: <deleted and retained exact refs, or not requested>
```
