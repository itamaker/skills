# Verification stages

| Stage | Scope and owner | Completion evidence |
| --- | --- | --- |
| Worker loop | Changed behavior, affected dependencies, necessary lint/type/build checks; worker | Exact commands, selection rationale, revision, results |
| Draft PR | Fast affected checks; CI | Artifacts and actionable failures for the current commit |
| Ready PR / merge candidate | Affected checks for the exact candidate (below); full suite only where the table below calls for it; CI | Required checks pass for the exact candidate, including integration with current base |
| Post-merge | Smoke/integration health; CI, CoS monitors | Main remains healthy; investigate or revert through authorized process |
| Nightly / release | Full suite, expensive platform matrix, soak, load, broad compatibility; CI | Reports with an owner; release-critical results gate release |

## What runs before a merge

The default before merging and deploying to a non-production target (dev, staging, a preview) is the **affected set**: tests covering the changed and added code, the direct consumers of any changed shared interface, and the build, typecheck and lint for the touched packages. A ready PR runs it; a new head invalidates previous head evidence, with one refinement: evidence binds to the patch, not only the commit. When a rebase or cherry-pick moves the head, compare `git patch-id` of the verified range with the new range; an identical patch-id keeps its check and review evidence, and only the integration with the new base needs fresh checks. A changed patch-id re-runs the affected set. Record the patch-id beside the revision wherever evidence is recorded for reuse. A merge queue may produce a different integration candidate that must pass its checks too.

| Situation | What runs before merge |
| --- | --- |
| Fast or standard lane, merging or deploying to a non-production target | Affected set only |
| Affected set cannot be determined (no test mapping, a cross-cutting change) | The tests of every touched package and its consumers; the full suite only when even that cannot be scoped |
| High-risk lane | Affected set, the full suite, and independent verification |
| Production deploy or release | Full suite on the release candidate, once; reuse it for an unchanged revision |
| Repository-required check, or the user asks | What the repository or the user names |

A project rule the user stated about test scope wins over this table. Repository-required checks still gate merging; Shipyard does not waive them, but it does not add a local full-suite run on top of them either. If a required CI job runs the whole suite on every PR and that has become the bottleneck, tell the user once and suggest moving it to the production or nightly stage; changing a required check is the user's decision.

A full suite catches what the affected set missed; run it nightly, after a batch of merges, or before production, not before each dev deploy. A failure found there becomes the next ticket.

Whatever runs longer than about a minute (a full suite, a broad package run, a build) runs in the background or in a `verify-worker`, never as one foreground call that keeps the coordinator from answering the user. See [continuous rounds](coordination.md#continuous-rounds).

For GitHub Actions, a typical split is a fast workflow on Draft and non-Draft `pull_request` updates that runs the affected set, and the full suite on the production branch, on releases, on a schedule, or on `merge_group` when the repository uses a merge queue. A candidate already verified by an equivalent job need not be repeated without a new revision/environment reason. Shard/cache expensive jobs, cancel superseded runs for the same PR, and keep deterministic health checks distinct from flaky/soak jobs. Never use path filters that silently omit a required correctness gate.

Repository-required checks override this default placement; the coordinator records how they will be satisfied rather than duplicating the full suite across workers. Configure branch protection/rulesets when authorized so required checks gate merging; a workflow file alone does not enforce this. A skipped, missing, cancelled, stale, or failed required run is not a pass. Document baseline failures and retain open acceptance; do not label unexecuted checks successful.

Without CI, CoS assigns **one integration verification task** for the combined candidate to `verify-worker`, running in the background, or performs it directly. It runs the affected set of the combined candidate; it runs the full suite only where the table above calls for it. Record the exact revision/environment and result; implementation workers still run only related checks. Use `ci-worker` for actual pipeline/runner/environment failures, not as a watcher of healthy deterministic jobs. Establish CI when repeated integration verification becomes the bottleneck.

Muse: GitHub Actions are not assumed; when they are unavailable for the repository at hand, use the without-CI mapping above; see [muse.md](muse.md).

The PM/CoS owns acceptance; CI proves automated checks, not all product requirements. Use independent functional verification for high-risk user behavior. Reuse current check/review artifacts, summarize failures, and request specialist analysis only after bounded investigation cannot resolve the problem.

## Proposed lessons

An advisor validating a proposed lesson checks generality, not just correctness: the lesson must hold outside the project it came from — no project names, repo paths, commit hashes, version numbers, or product-specific identifiers — and must not duplicate a lesson already in the role's file. A lesson that cannot be stated without one of those is rejected, not filed. The entry format and lifecycle are in [lessons.md](lessons.md).
