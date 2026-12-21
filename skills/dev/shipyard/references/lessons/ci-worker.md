---
lessons:
  - id: cw-001
    added: 2026-11-24
    status: active
  - id: cw-002
    added: 2026-11-29
    status: active
  - id: cw-003
    added: 2026-11-29
    status: active
  - id: cw-004
    added: 2026-11-30
    status: active
  - id: cw-005
    added: 2026-11-30
    status: active
  - id: cw-006
    added: 2026-11-30
    status: active
  - id: cw-007
    added: 2026-12-08
    status: active
  - id: cw-008
    added: 2026-12-18
    status: active
  - id: cw-009
    added: 2026-12-21
    status: active
---

# CI-worker lessons

General lessons for the ci-worker role. Read at entry, before starting
work. Protocol: [lessons.md](../lessons.md).

## [cw-001] Capture a producer's output before grepping it under pipefail

- Trigger: A shell gate asserts on `producer | grep -q pattern` with `set -o pipefail`.
- Pattern: The check intermittently fails on a binary that provably satisfies it — a SIGPIPE race: the producer dies on a closed pipe as grep exits.
- Do instead: Capture the producer's output to a variable or file first, then grep the captured output.
- Why: The failure reads as a product defect and burns a re-run, while the product was never at fault.

## [cw-002] Auto-retry only the one named known flake

- Trigger: A harness or CI step retries a failing check to absorb a known flake.
- Pattern: Retrying any failure, so a real regression gets absorbed and reported as a pass.
- Do instead: Retry only the one named known-flaky check, and only when it is the sole failure; any other failure exits non-zero immediately.
- Why: A blanket retry reintroduces exactly the masking the retry was meant to work around — the flake hides, and so does everything else.

## [cw-003] Isolate temp state per concurrent test run

- Trigger: Multiple test runs execute concurrently on one machine.
- Pattern: Sharing one temp directory, so one run's stateful artifacts pollute another run's assertions and a passing test turns flaky with no code change.
- Do instead: Give each concurrent run its own temp directory and clean it up afterwards.
- Why: Shared temp state makes failures unreproducible and untraceable to any single change.

## [cw-004] Fetch licence-restricted data at runtime and design for its absence

- Trigger: A feature needs data whose licence forbids redistribution.
- Pattern: Embedding the data in the deliverable, or assuming it is present from the first run.
- Do instead: Fetch the data at runtime and design the feature to behave correctly — empty, not broken — until the first fetch completes.
- Why: An embedded copy violates the licence, and a feature that assumes present data fails on every fresh install before the first fetch.

## [cw-005] Clear an interrupted run's leftover artifacts before re-running

- Trigger: Re-running a script that was killed mid-run.
- Pattern: Re-running over the killed run's leftovers, so a stale artifact makes the next run's tree dirty or its result untrustworthy.
- Do instead: Remove the leftovers the killed run never cleaned up before re-running, and confirm the tree is clean.
- Why: A script's own cleanup only runs on the paths it reaches; a killed run never reaches it, so its leftovers outlive it.

## [cw-006] A break mutation must produce the intended failure mode, and the break worktree must self-restore

- Trigger: A harness break leg that reverts a migrated call site to the old direct call.
- Pattern: Reverting only the function name while keeping the helper's argument list (the helper takes `(t, st, opts)`, the direct call takes `(st, opts)`), so the leg fails with a compile error instead of the intended lint failure; and a break leg with no restore, so a mid-leg failure leaves the break worktree dirty for the next run.
- Do instead: Rewrite the whole call expression (name and arguments) in the mutation, assert the failure output contains the expected signal (not just a non-zero exit), and install an EXIT-trap restore in every break leg.
- Why: A compile error "fails" the leg for the wrong reason and hides whether the test actually discriminates; a dirty break worktree poisons the next harness run.

## [cw-007] Archive the CI run's full log and the failing gate's log as round evidence

- Trigger: A CI run finishes with a failing gate.
- Pattern: Reporting the gate result from the console summary while the per-gate log is deleted or never saved, so a later reader cannot re-check what failed.
- Do instead: Save the full run log and the failing gate's log under the round's evidence directory, and cite their paths in the triage note; treat a gate result without its log as unproven.
- Why: The summary names the gate, not the failure; without the log the triage is trust, and a missing log is exactly what a wrong "flake" call would hide behind.

## [cw-008] Packaging build deps vanish on environment replacement; probe them before the release step, queue on the package lock

- Trigger: A release pipeline whose packaging step needs system build dependencies (GUI dev libraries, compilers) in an environment that is periodically replaced, restoring recorded packages in the background.
- Pattern: The ship reaches packaging, fails on missing dev files, and the obvious install collides with the background restore holding the package-manager lock for many minutes; each retry without a lock timeout fails instantly.
- Do instead: Probe the packaging prerequisites (pkg-config entries, tool presence) at round start, not at packaging time; when installing, pass a lock timeout so the install queues between restore transactions instead of failing, and expect mirror fetch failures to need one retry after an index refresh.
- Why: The dependency gap is predictable after every replacement; discovering it at packaging serializes the whole release behind the slowest restore.

## [cw-009] Wall-clock bound tests flake under shared load; triage before rerunning the full gate

- Trigger: A full-suite gate fails only on tests asserting a wall-clock bound (linearity/bounded-time checks) on a shared, oversubscribed host.
- Pattern: Rerunning the whole gate blindly either passes by luck (teaching nothing) or fails again on a different timing test, while the real question — did this change regress the bounded code — goes unanswered.
- Do instead: Check whether the failing code was touched this round, run the exact tests standalone, and if needed run them at the previous release to compare; only then rerun the full gate once for a clean record, keeping every run's log.
- Why: Untouched code plus standalone passes plus a prior-release comparison is evidence of load flake; a bare rerun is just a coin flip with a log.
