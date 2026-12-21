# Implementation-worker lessons detail: Evidence, harnesses, and test design

Open before writing or trusting a differential/mutation harness, a test seam, a screenshot check, or an evidence record. These lessons keep their original wording and ids;
the core file is [implementation-worker.md](../lessons/implementation-worker.md).

## [iw-002] Parameterize the harness target

- Trigger: A differential harness must run both before and after merge.
- Pattern: Hardcoding the branch under test as the harness target.
- Do instead: Parameterize the harness target (branch or merge commit) so the same harness runs unmodified on the branch and on main after merge.
- Why: A hardcoded target forces a patched copy for the post-merge run, and the patch itself becomes something to verify.

## [iw-003] Check the fallback, not just the absent symptom

- Trigger: Removing or scoping a rule that produced a visible symptom.
- Pattern: Declaring the fix done when the old symptom is gone.
- Do instead: Inspect the final rendered state and check what the fallback now shows — a scoped rule can expose a default you never wrote.
- Why: The absence of the old symptom is not proof the new state is correct.

## [iw-005] Preserve an interrupted run's partial output before re-running it

- Trigger: A long-running query or analysis is cancelled mid-run.
- Pattern: Re-running it overwrites its output file, so the cancellation itself leaves no artifact.
- Do instead: Copy or rename the cancelled run's output file (or its partial output) to a preserved name before the re-run.
- Why: The interruption is itself evidence — what was running and how far it got — and once overwritten it can only be described in prose.

## [iw-008] When the defect is a missing key, assert presence and type, not just a count

- Trigger: Writing a test for a defect where a field is missing from a result.
- Pattern: Asserting only that a count is zero — a nil collection also has length zero, so the test passes on the broken code.
- Do instead: Assert the field is present and of the right type (an empty array, not nil).
- Why: A count assertion cannot discriminate a missing key from an empty one; only a presence-and-type assertion can.

## [iw-009] Test emptiness on the normalised form, not the raw value

- Trigger: Deciding whether a value is empty or meaningless.
- Pattern: Testing the raw value, which looks non-empty.
- Do instead: Apply the same normalisation the matcher uses first, then test the normalised form.
- Why: A value can be non-empty raw and empty after normalisation, and the raw check misses it.

## [iw-011] Confirm the current published number of a numbered spec before implementing against it; do not implement from a remembered draft number

- Trigger: Implementing against a numbered specification.
- Pattern: Implementing against the draft number remembered from earlier work.
- Do instead: Fetch the current published text and confirm the number first.
- Why: Draft numbers change on publication, and an implementation built to a superseded draft silently diverges from the live spec.

## [iw-012] Judge a lane's scope on the merge diff, not on the post-merge tree

- Trigger: A harness scope check diffs a base commit against a tree that already contains other lanes.
- Pattern: Treating the scope failure as a lane overreach.
- Do instead: Evaluate scope on the merge diff (merge-base to branch tip); record a base-comparison failure on the merged tree as a harness artifact, not a scope violation.
- Why: The merged tree legitimately contains other lanes' files, so a tree-versus-base diff cannot distinguish this lane's scope.

## [iw-014] Verify a monitor by the monitored process's own output

- Trigger: A supervisor or watchdog reports success for a process it restarts or watches.
- Pattern: Trusting the supervisor's success report while the watched process has produced no output of its own for days.
- Do instead: Check the watched process's own output record (its log, its last completed cycle) to confirm it is actually running; treat a supervisor success with a silent watched process as a failure.
- Why: A supervisor can report success for restarts that never produce work; only the watched process's own output proves it is alive.

## [iw-015] When a shared step fails, do local work and report the exact block

- Trigger: A step that depends on a shared transport or service fails mid-round.
- Pattern: Retrying the failed step in a loop, or stalling all work until the step succeeds.
- Do instead: Continue with work that does not need the failed step, defer the step to the end, and report the exact failure (what failed, with what error) instead of retrying.
- Why: Loop-retries burn the round and can mask a degraded service as a transient; local work keeps the round moving and the exact error tells the coordinator what is actually blocked.

## [iw-017] A timing-sensitive test needs margin, not just a green run on a quiet machine

- Trigger: A test with a bounded retry or timeout budget over shared, serialised work.
- Pattern: Passing the test on a quiet machine and calling it green, while under normal load it sits one attempt from its budget edge.
- Do instead: Measure the margin under load (attempts consumed vs budget, per-operation hold time vs total work) and widen the budget or shrink the work until the test passes with headroom; for scheduled or recurring behavior, also coalesce overlapping runs and design the test to be load-insensitive rather than merely raising the timeout.
- Why: Load is the normal condition, not the exception; a test with no margin fails exactly when the suite needs it most.

## [iw-018] Pin a negative control's baseline to a fixed pre-feature commit

- Trigger: A differential check compares a target against a baseline control that is meant to predate the feature.
- Pattern: Defaulting the baseline to the moving main branch, so the control silently stops being pre-feature the moment the feature merges.
- Do instead: Pin the baseline control to a fixed pre-feature commit (or an explicit snapshot), and assert on every run that the check is using the pin rather than the moving default.
- Why: A negative control that has quietly absorbed the feature proves nothing — it passes whether or not the feature works.

## [iw-019] Create every scratch directory a run names before invoking it

- Trigger: A test or build run is given a custom temporary-directory path.
- Pattern: Passing a path that was never created, so the tool fails opening files inside it and the failure reads as a code or build defect.
- Do instead: Create every scratch or temp directory the run names before invoking it, and fail fast with a clear message if a named directory is missing.
- Why: A missing directory is an environment defect, but its error signature mimics a code defect and burns a full re-run plus triage.

## [iw-020] Verify a harness fixture is unchanged after a break run

- Trigger: A differential harness deliberately breaks the feature and re-runs.
- Pattern: Trusting the pass while the break run itself wrote into the fixture, so the evidence no longer describes the intended fixture.
- Do instead: Verify the fixture is unchanged after the break run; if it drifted, remove the drift and re-run clean before trusting the result.
- Why: A harness that mutates its own evidence certifies a fixture that was never tested.

## [iw-022] Edit a table row by a unique anchor, not by replacing the whole row

- Trigger: Editing one row of a shared table in a document.
- Pattern: Replacing the whole row as the edit text, so a near-identical neighbouring row matches instead and gets overwritten.
- Do instead: Anchor the edit on a short unique string (such as the next section header) and verify the row order after every table edit.
- Why: Whole-row replacements match neighbouring rows that differ by a word, and the overwrite is silent until someone re-reads the table.

## [iw-023] A pre-existing failure in a file your change touches is in scope when it blocks your own verification

- Trigger: A change touches a file whose tests already fail on the unmodified tree.
- Pattern: Treating the pre-existing failure as out of scope and leaving your own verification leg failing.
- Do instead: Fix the pre-existing failure when your own verification would otherwise fail, and verify the fix against the pre-change failure.
- Why: A verification leg that cannot pass on your change cannot certify it; the failure blocks the lane whether or not the lane caused it.

## [iw-024] Do not strengthen a check that a prior step already makes redundant

- Trigger: A check looks too weak — it tests only existence where liveness seems required.
- Pattern: Strengthening the check without tracing the call chain.
- Do instead: Trace the call chain first; if an earlier step already probes liveness, document the ordering and leave the check as it is, and respect any test that pins the behaviour.
- Why: The "fix" adds no protection, and it risks breaking behaviour that existing tests deliberately pin.

## [iw-025] A stalled measurement script is a harness defect until proven otherwise — run the blocked step manually

- Trigger: A shell measurement script stalls after the load section, in a post-load wait or report block.
- Pattern: Assuming the product hung, and burning the round debugging the product.
- Do instead: Check for a visible child process first; then run the blocked step (profile top, wait target) manually, with stdin closed and a timeout. If it completes in seconds, record the stall as a harness-script defect with the cause marked undetermined and move on.
- Why: A stall with no child process visible cannot be the product holding the script; the script is waiting on something that already finished. The manual run is the discriminating evidence, and it costs seconds.

## [iw-027] In a shell harness, quoting, trap, and worktree placement each silently void a leg — audit all three

- Trigger: Writing a differential harness as `sh run.sh` with `sh -c` legs, trap-based restore, and separate base/break worktrees.
- Pattern: Single quotes inside a `sh -c '...'` block terminate the outer quoting (`awk '$2 == ...'` expands `$2` under `set -u`); an EXIT-trap restore whose last command fails rewrites the script's exit code; a break worktree pinned at base has no lane code to mutate.
- Do instead: Never put a single quote inside a `sh -c` block (use escaped double quotes); end every trap restore with an explicit success path (an `if` statement, or a trailing `true`); pin the break worktree at the lane tip, detached.
- Why: Each of the three silently voids a leg — a quoting slip fails the wrong leg, a trap failure flips a pass to a fail (or hides one), and a base-pinned break worktree makes mutations no-ops — and the harness then certifies code it never stressed.

## [iw-028] A source-scanning lint must match the call, not the substring

- Trigger: A lint test that scans test sources for a forbidden direct call (for example `NewHandler(`) to enforce a helper.
- Pattern: Matching the bare substring, which also matches identifiers containing it (`TestNewHandlerFoo(` trips on its own signature line).
- Do instead: Require the match to be a real call — check the character before each occurrence is not an identifier character (`[A-Za-z0-9_]`), and probe the lint with a bypass file before merging.
- Why: A lint that false-positives on legal names gets disabled or ignored, and then the rule it was meant to pin is unguarded.

## [iw-029] A test that passes on base is a regression guard, not differential evidence — label it

- Trigger: A harness leg whose new test passes on base (for example a test of a pre-existing unwrap peel that a lane merely wires a new leg into).
- Pattern: Claiming it as base-fail evidence, or silently letting it stand in for a differential leg.
- Do instead: Label it a regression guard in the harness header, keep the differential proof on the test that actually fails on base, and give the guard its own fail-proof (a break mutation or a broken-chain mode).
- Why: A test that cannot fail on base proves nothing about the lane's delta; mislabeling it inflates confidence in exactly the seam the lane changed.

## [iw-030] Restore a fail-proof mutation with a targeted inverse, never a whole-file checkout

- Trigger: Proving a new test can fail by temporarily breaking the code under test, then restoring it.
- Pattern: Undoing the break with `git checkout -- <file>`, which reverts the whole file and silently wipes the lane's own changes in it.
- Do instead: Save a copy of the good file first, apply the break, then restore from the saved copy and diff to confirm the restoration is byte-identical.
- Why: A whole-file revert destroys the work the test was written to cover, and the rewrite that follows is unverified duplication.

## [iw-031] Pin a "verbatim" external value with its literal, not with a constant that aliases it

- Trigger: A test claims a value (an error string, a header, a code) matches an external source verbatim.
- Pattern: Asserting the value against a named constant that itself holds the value, so the test passes even when the constant is wrong.
- Do instead: Assert the constant equals the literal taken from the source, in the same test that asserts the behaviour.
- Why: The alias hides the very deviation the test exists to catch, and a one-character drift then survives review precisely because the test is green.

## [iw-032] A fallibility claim needs its archived artifact, not a sentence

- Trigger: A worker reports a differential or mutation harness as proof that a new test can fail.
- Pattern: The report sentence claims the legs failed as designed, but no harness directory, script, or log is archived anywhere checkable.
- Do instead: Archive the harness (script, per-leg logs, baseline checksums) under the evidence directory and cite its path; treat an unarchived claim as unproven in the review.
- Why: Without the artifact the claim cannot be re-checked, and it silently degrades from evidence to trust — exactly where a wrong test would hide.

## [iw-033] Verify the served artifact before trusting a screenshot

- Trigger: Verifying a UI change by screenshotting a locally served app after rebuilding it.
- Pattern: A stale process still holds the port, so the rebuilt binary fails to bind and the screenshots show the old UI; identical before/after image hashes are the tell.
- Do instead: Before screenshotting, confirm the served asset is the new build (grep or hash the served file, or verify the serving process is the new one); kill stale holders by PID first and re-verify.
- Why: A screenshot of the old build proves nothing about the new one, and the failure mode is silent — the shots look plausible until the hashes are compared.

## [iw-034] A test double must finish the protocol's close handshake before tearing down the transport

- Trigger: A test double ends a session and then closes the connection.
- Pattern: Tearing down the transport as soon as the session's last data is sent, so teardown races the client's close handshake and the close frame is lost whenever teardown wins — an intermittent failure under the race detector that looks like a defect in the shared close path.
- Do instead: Wait for the read loop to end — close frame received or read error — before closing the transport, and do not let a failed write abort the read loop; verify with repeated runs under the race detector plus a control run through the shared path.
- Why: Teardown that beats the close handshake turns a deterministic exchange into a race, and the resulting flake misleads diagnosis toward the shared path that was never at fault.

## [iw-038] At merge time, sibling-lane harness stubs lag the merged code — update stubs, keep assertions

- Trigger: Two parallel lanes touch the same file and their differential harnesses are re-run on main after merging.
- Pattern: A harness that extracts real code segments or stubs the module environment fails on merged main with missing-symbol or changed-semantics errors, and the failure is misread as a product regression — or the assertions are weakened until it passes.
- Do instead: Treat stub/environment gaps as harness maintenance: add the sibling lane's new symbols to the stub context and update expectations to the merged semantics, without weakening what the assertions prove; re-run every lane's harness on the merged tree, not just the last-merged lane's. Also make the harness exit explicitly when the merged code starts timers that would keep the process alive.
- Why: Each harness was written against its own lane's tree; the merged tree is a third state neither harness saw, and only re-running all of them there proves the combination.

## [iw-043] Substring-count assertions flake when expected names are substring-related

- Trigger: A test verifies a structured response (symbol table, listing, manifest) by counting substring occurrences of each expected name in the raw body.
- Pattern: When one expected name is a substring of another (runtime.chanrecv inside runtime.chanrecv1), the count over-reports and the test fails on a correct response — intermittently, whenever the sampled names happen to be substring-related, which varies with environment, build mode, or race instrumentation.
- Do instead: Parse the response into records and assert exact per-record equality (identity field plus name), including record count and order when the protocol defines it. Keep the assertion at least as strong: wrong, duplicated, missing, extra, or out-of-order records must all fail. Prove the root fix with a synthetic substring-related case where counting fails and parsing passes.
- Why: Substring counting tests the text, not the structure; any name set with prefix relations makes a correct response indistinguishable from a duplicated one.

## [iw-054] Audit docs by false-claim markers, and verify every count by script

- Trigger: A documentation-sync lane after several feature rounds, where the spec/README may claim implemented things are missing (or vice versa).
- Pattern: Fixing the two known stale lines and stopping. Staleness clusters: the same era produced missing table rows, wrong counts (tools, commands, views, dataset sizes), routes added without doc rows, and honesty caveats that were true when written and false now — or still true and must be kept. Hand-counting registries miscounts.
- Do instead: Grep the docs for false-claim markers (unimplemented, stub, not supported, TODO, and their equivalents in the doc's language) and adjudicate every hit against code with a file:line citation — fixed, or still-true and kept. Verify every numeric claim by script against the registry/source of truth (count entries, compare name sets both directions), and check route/command tables against the dispatcher, not against memory. Keep unverified-live-interop caveats unless evidence actually changed.
- Why: Docs drift in batches, not lines; a marker sweep plus scripted counts is the only way the audit is complete rather than anecdotal, and citations keep the next audit cheap.

## [iw-087] A test seam that exists but is unwired on one copy of an operation silently defeats stubbing

- Trigger: Duplicated operations (lookup vs probe, direct vs delegated) where a stub seam (transport, dialer, resolver, refresher) was added to one copy, or a delegation constructs its delegate with empty dependencies.
- Pattern: Tests inject the fake and pass, yet the unwired copy really dials/resolves/fetches — visible only as environment-dependent outcomes, slow tests, or sandbox approval cards. Each new seam looks complete in isolation.
- Do instead: When adding a seam, grep every construction of the underlying client and every delegation that rebuilds dependencies; pass seams through explicitly and assert the fake was actually called the expected number of times (count assertions pin wiring, not just outcomes). Treat "environment-dependent" comments in tests as a tell for real network use.
- Why: Stubbing is a property of the whole call graph; one unwired copy reopens the real path.

## [iw-125] A filesystem guard in front of a seam must keep the seam contract

- Trigger: Adding a stat/regular-file guard before an injectable read seam to stop FIFO/device blocking opens.
- Pattern: The guard refuses on stat error, but the seam's contract includes supplying content with no real file present, so distant callers' seam tests break while the guard's own lane tests pass.
- Do instead: Split the stat outcomes: exists-but-not-regular refuses by name before either path; missing is the seam's to decide when a seam is substituted and the stat error stands without one; other stat errors still refuse. Run the seam consumers' tests, not only the guarded package.
- Why: A guard changes the seam's observable contract; only the dangerous state (present non-regular file) needs refusing.

## [iw-136] Linearizing a quadratic scan needs a differential oracle, not spot checks

- Trigger: Rewriting order-sensitive merge/removal/batch scans from quadratic to indexed linear.
- Pattern: Anchor/index models diverge on separator ownership, duplicate and fold-equal names, terminal-marker placement, and recorded-order claiming; example tests pass while rare shapes reorder, drop, or double-count.
- Do instead: Keep the original algorithm as a test oracle (and as a runtime fallback for irregular inputs the model cannot represent), differential-test thousands of generated cases including duplicates, fold variants, and marker variants, and pin equivalence of counts and error/panic behaviour, not just output lines. Scaling guards assert completion on large inputs without timing asserts.
- Why: The value is identical semantics at lower complexity; only an oracle distinguishes a linearization from a behaviour change.

## [iw-141] Interface-typed helpers defeat stack-buffer claims; pin bytes not counts

- Trigger: A hot path hashes or copies through a reused buffer passed to a helper typed on an interface (hash, writer, reader).
- Pattern: The buffer escapes to heap because the compiler cannot devirtualize through the interface parameter, so a "reused stack buffer" comment is false and each call heap-allocates the full buffer; an allocation-count test stays flat and cannot see it.
- Do instead: Inline the writes where the concrete type is known (or use a concrete type/generic), verify with escape analysis (`-gcflags=-m`) that the buffer does not move to heap, and pin allocated bytes per op in the test, not only allocation count.
- Why: Allocation count is flat under exactly the regression that matters; bytes are the claim, so bytes are what the test must pin.

## [iw-153] Warning-only checks must be cheaper than the typo they catch

- Trigger: Adding validation warnings (unknown keys, near-miss hints) that run on load, import, and editor change events over attacker- or converter-shaped input.
- Pattern: Per-item hint computation rebuilds candidate sets, sorts, and runs unbounded edit distance for every unknown token, including tokens past the warning cap; a mangled file makes validation orders of magnitude slower than parsing it.
- Do instead: Precompute candidate sets once per category, length-gap reject before scoring, bound the distance computation with early abandonment, memoize per validation pass, and skip hint work once the retained-warning cap is full (except where the hint decides whether to name at all). Pin with a structural test plus a generously bounded timing guard on the mangled shape.
- Why: A check that stalls loading or typing gets disabled or bypassed, losing the security warning it exists to emit.

## [iw-185] Split quiet and explain evaluation, differential-test them

- Trigger: A hot decision path always builds human-readable trace/explain output that only diagnostics consume.
- Pattern: Per-candidate string formatting and redaction dominate allocations on late-match/fallthrough shapes, while the live caller discards the trace.
- Do instead: One evaluator with an explain flag: identical matching, callback order/counts and short-circuiting, skipping only reason construction and explain-only collections. Differential-test quiet vs explain over every branch (policy, index, callback counts, nested shape) and benchmark allocs on the worst shape.
- Why: Trace cost paid per request for a diagnostic nobody reads is pure overhead; a flag split without differential tests invites semantic drift.
