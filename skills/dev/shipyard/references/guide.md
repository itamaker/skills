# Guide: a first real task

One walkthrough, start to finish. The task: a login endpoint returns 500
for expired refresh tokens instead of 401. Substitute your own task; the
shape is the point.

## 1. Initialize once

```text
/shipyard --init --dry-run
/shipyard --init
```

The dry run shows what was discovered (manifests, entry points, checks,
CI) and writes nothing. The real run creates `.shipyard/project.json`
and `.shipyard/verify.md`. Read the verify guide; correct any check
command discovery got wrong. That file is now the project's source for
how a change gets proven.

## 2. Route the task

Auth surface, so the lane is **high risk** even though the fix will be
small. A defect with a symptom, so the playbook is
[bug fix](playbooks/bug-fix.md). Roles: architecture review only if the
fix moves a shared contract; a review panel for the change; a fresh
`verify-worker` for independent verification. If unsure, ask which setup
fits and answer from [routing.md](routing.md).

## 3. Restate, then reproduce

Restate the goal in one line with its proof: expired refresh tokens get
401 with the standard error body, proven by the auth test suite and a
manual call against the dev server. Then reproduce before touching
code: the failing call, its exact response, and the test that should
have caught it. No reproduction, no fix.

## 4. Dispatch with a bounded brief

The implementation worker's brief names the objective, the owned files,
the acceptance criteria, the checks to run, the playbook, and the
delivery authorization (here: none yet; the coordinator decides after
review). The criteria are the whole bar; the worker adds no gates and
asks the user nothing directly.

## 5. Review and verify independently

Checks pass at the exact candidate revision. The panel seats review the
same candidate without seeing each other's findings; findings without a
checkable consequence are suggestions. The verify-worker, who did not
write the fix, exercises the endpoint as a client would and reports
against each criterion.

## 6. Deliver inside the authorization

The coordinator accepts criterion by criterion with revision-specific
evidence, then delivers exactly what the standing delivery policy
allows: a PR, a merge, a deploy to the named target, or a report and a
stop. Branch cleanup after merge follows the guarded cleanup command,
never a manual delete spree.

## 7. Close the round

Scorecard first, then the lessons harvest: what the round taught, filed
only if it generalizes. A correction seen for the second time becomes a
lint, a check, or a contract field, not another paragraph.

## Overnight variant

The same shape runs unattended when the user authorizes it: a ready
queue, a budget, stop conditions, and a delivery policy. The round ends
on a blocker only the user can clear, a decision only the user can make,
or an empty queue, and the catch-up report leads with what is waiting on
the user.
