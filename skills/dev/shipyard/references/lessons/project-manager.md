---
lessons:
  - id: pm-001
    added: 2026-11-23
    status: active
  - id: pm-002
    added: 2026-11-23
    status: active
  - id: pm-003
    added: 2026-11-23
    status: active
  - id: pm-004
    added: 2026-11-23
    status: active
  - id: pm-005
    added: 2026-11-23
    status: active
  - id: pm-006
    added: 2026-11-25
    status: active
  - id: pm-007
    added: 2026-11-29
    status: active
  - id: pm-008
    added: 2026-11-29
    status: active
  - id: pm-009
    added: 2026-11-30
    status: active
  - id: pm-010
    added: 2026-12-07
    status: active
  - id: pm-011
    added: 2026-12-08
    status: active
  - id: pm-012
    added: 2026-12-13
    status: active
  - id: pm-013
    added: 2026-12-14
    status: active
  - id: pm-014
    added: 2026-12-16
    status: active
  - id: pm-015
    added: 2026-12-16
    status: active
  - id: pm-016
    added: 2026-12-17
    status: active
  - id: pm-017
    added: 2026-12-17
    status: active
  - id: pm-018
    added: 2026-12-17
    status: active
  - id: pm-019
    added: 2026-12-17
    status: active
  - id: pm-020
    added: 2026-12-18
    status: active
---

# Project-manager lessons

General lessons for the project-manager role. Read at entry,
before starting work. Protocol: [lessons.md](../lessons.md).

## [pm-001] Verify a lane worker's checkout is a linked worktree before it starts

- Trigger: A lane worker sets up its own checkout to implement a branch.
- Pattern: The worker builds in a standalone clone instead of a linked worktree of the main repo, so its branch does not exist in the main repo's object store and the merge fails.
- Do instead: Verify the checkout is a linked worktree of the main repo before work starts; if a standalone clone is found, fetch its branch into the main repo before attempting the merge.
- Why: A branch that lives only in a separate clone cannot be merged until it is fetched into the repo being merged into.

## [pm-002] A quiet worker's branch tip is checked before assuming it is stuck

- Trigger: A worker goes quiet past its expected completion with no handoff.
- Pattern: Assuming it is stuck and re-dispatching the same work.
- Do instead: Check the worktree/branch tip for new commits first; a missing handoff does not mean missing work.
- Why: Re-dispatching work that is already done duplicates effort and can create conflicting branches.

## [pm-003] Parallel lanes sharing a file are merged sequentially with the shared invariant re-verified

- Trigger: Two parallel lanes touch the same shared file.
- Pattern: Merging both and treating the conflict resolution as mechanical.
- Do instead: Merge sequentially; the coordinator resolves the conflict at merge time and re-verifies the merged result (tests plus the shared invariant the file expresses); apply the advisor's stated resolution recipe exactly, and re-verify every call site the conflict touched, not just the merged file.
- Why: A conflict in a shared file is where two lanes' assumptions meet, and only the merged result shows whether both still hold.

## [pm-004] "Ready for review" is a request for review, not a review

- Trigger: A worker reports "ready for review" but cannot invoke reviewers itself.
- Pattern: Treating "ready for review" as reviewed and merging.
- Do instead: The coordinator obtains the review itself before merging; "ready for review" is a request for review, not a review.
- Why: Review coverage is the coordinator's responsibility when the worker has no way to obtain it.

## [pm-005] A post-GO suggestion needs the reviewer's stated re-proof, nothing more

- Trigger: A reviewer returns GO with an optional hardening suggestion.
- Pattern: Either ignoring the suggestion silently or demanding a full re-review after adopting it.
- Do instead: Adopt it only if the reviewer stated what re-proof suffices — if they did not, ask them to name it rather than guessing — run exactly that, and record it.
- Why: The reviewer's stated re-proof is the contract for the change; anything more wastes a review cycle, anything less leaves it unproven.

## [pm-006] A blocked review channel is neither a review nor a reason to freeze

- Trigger: The coordinator cannot reach any reviewer — the review channel itself has failed, not merely a worker that cannot invoke one.
- Pattern: Stalling the round waiting for the channel, or merging the work unreviewed.
- Do instead: Verify the work yourself where the rules allow, record exactly what could not be independently reviewed, and report the block upward.
- Why: A blocked channel is not a review, but it is also not a reason to freeze the round — the work can still be checked within authority and the gap made explicit.

## [pm-007] Verify the branch tip, the tree, and the commit's file list before merging

- Trigger: Merging a lane branch after a fix-up round or after any incident touching the worktree.
- Pattern: Merging on the strength of the worker's report without checking the branch tip, the tree, and the commit's file list yourself.
- Do instead: Before merging, verify the branch tip matches the reported commit, the tree is clean, and the commit's file list contains exactly the lane's files — a stray staged change or a restored worktree can otherwise land silently.
- Why: The merge is the last gate; a wrong tip, a dirty tree, or a swept-in unrelated change becomes main's history.

## [pm-008] Triage a green-to-red flip for environment causes before treating it as a code regression

- Trigger: An independent re-run of a previously green verification fails on unchanged code.
- Pattern: Reporting the failure as a regression and re-running or re-opening work before checking whether the environment changed.
- Do instead: Check the failure signature first — missing files or directories, missing tools, unavailable services, a replaced machine — and only treat it as a code failure once the environment is ruled out.
- Why: Environment defects are the commonest cause of a green-to-red flip on unchanged code, and acting on them as regressions wastes the round.

## [pm-009] A conditional verdict caused only by an unrun check is completed by the coordinator, not re-asked

- Trigger: A reviewer's verdict is conditional only because the reviewer could not run the checks.
- Pattern: Sending the work back for another review round, or treating the conditional verdict as a block.
- Do instead: The coordinator runs those checks itself and records the substitution explicitly; a file-only re-review does not block a merge the coordinator has independently verified.
- Why: The review itself was delivered and only its execution was missing; re-asking the reviewer re-runs the whole review for a gap the coordinator can close directly.

## [pm-010] A conditional verdict with an exactly specified small fix is closed by the coordinator, not re-dispatched

- Trigger: A reviewer's verdict is conditional on a defect whose fix is exactly specified (file, lines, replacement) and small enough to apply without design judgment.
- Pattern: Re-dispatching the worker for a one-line change, costing a full round trip for work the specification already contains.
- Do instead: The coordinator applies the fix on the lane branch, runs the verification the reviewer named, commits it as a fix commit, and merges; re-dispatch only when the fix needs design judgment the specification does not supply.
- Why: The round trip costs more than the fix, and the exact specification plus the coordinator's own re-run is the same evidence a re-dispatch would produce — unlike pm-009, which covers a verdict conditional only because checks were never run.

## [pm-011] Rebase a lane branch onto current main before merging, and check the range diff

- Trigger: A lane branch was forked before a commit landed on main.
- Pattern: Merging the branch as-is, so a diff against the main tip shows the just-landed main commit as a deletion — and any squash or diff-apply of that range silently deletes it.
- Do instead: Rebase the branch onto the current main tip before merging, then confirm the range diff no longer touches files outside the lane.
- Why: A plain merge preserves the main commit, but the misleading range diff invites a destructive merge method, and the rebase is conflict-free when the main commit touches only files outside the lane.

## [pm-012] Persist resumable state before an interruptible step

- Trigger: The coordinator is about to run a long or interruptible step (full CI, packaging, a release sequence) or pause a round with work remaining.
- Pattern: Keeping the verified facts and the remaining steps only in the conversation, so if the coordinator dies mid-step a successor must redo finished verification or guess what was already established.
- Do instead: Before the step, write to disk the exact remaining steps in order, the verified facts with their evidence (log paths, exit codes, exact file sets and counts), and any drafted artifacts; a successor resumes from that note and re-verifies only what the note does not establish.
- Why: Coordinators and sessions die mid-round; persisted state is what makes pickup cheap and safe instead of a re-run of the whole round.

## [pm-013] Experience/optimization rounds: measure first, land safe wins, prototype the rest

- Trigger: A round scoped as "page experience and optimization" or similar open-ended quality work.
- Pattern: Jumping straight to changes from impressions, mixing safe fixes with structural/visual redesign in the same lanes, so review cannot tell measured wins from taste and the user is presented with landed redesigns they never approved.
- Do instead: Audit first with measurements (payload sizes, request counts per round, contrast ratios, screenshots) and rank findings; land only the safe, measurable wins as reviewed lanes; put bigger visual/layout changes in a standalone prototype with explicit decision items (each including a keep-current option) for user review before they enter the product.
- Why: Measurements make the audit falsifiable and the wins provable; the prototype split keeps reversible fixes shipping while irreversible taste decisions stay with the user.

## [pm-014] Approved prototype decisions need an explicit mapping onto the real UI before implementation

- Trigger: The user approves a combination of options from a prototype built with synthetic content (placeholder labels, invented button sets, simplified layouts).
- Pattern: The ticket repeats the prototype's wording literally, but the real screen has different elements — the named button or label does not exist — so the worker silently invents the correspondence and the interpretation never reaches the user.
- Do instead: In the ticket, state the decision's principle and the coordinator's explicit mapping onto the real elements (which real control plays which prototype role), require the worker and advisor to flag the mapping in their reports, and relay it in the ship report as an interpretation, not a literal port.
- Why: Synthetic prototypes decide principles, not element identity; an unrecorded mapping is an unreviewed product decision hiding inside an approved one.

## [pm-015] Merge each lane as soon as its review passes; never accumulate unmerged lanes

- Trigger: Coordinating parallel lanes in an environment where the coordinator process can die without warning (host replacement, session loss) before the round's ship step.
- Pattern: Lanes are built and reviewed but held unmerged until the whole round is ready to ship; the coordinator dies in that window, and the next coordinator inherits built-but-unmerged branches with no recorded verdicts — re-reviewing finished work or stalling the ship while state is reconstructed.
- Do instead: Merge incrementally — the moment a lane has its advisor GO (or conditional fixes applied and re-verified), merge it to main, push, and re-run its harness on main before moving to the next lane. Respect merge-order dependencies between lanes, but never let a mergeable lane wait for its siblings. Record verdicts in commit messages so a successor can trust them without re-asking.
- Why: Merged-and-pushed work survives coordinator death; unmerged branches plus unrecorded verdicts do not. Incremental merging bounds the loss from any single failure to the one lane in flight.

## [pm-016] Finishing a dead coordinator's round: re-verify merged lanes on main, don't trust inherited state

- Trigger: Taking over a round whose coordinator ended mid-batch — some lanes merged, one or more pending, ship step not done, and no recorded harness evidence for the merged lanes.
- Pattern: Assuming merged means verified and shipping on top. The merge commits survive, but whether each lane's harness ever ran on main died with the coordinator; a lane can be merged, pushed, and broken in combination with its siblings.
- Do instead: Reconstruct state from the repository alone (main HEAD vs remote, unmerged lanes, tree cleanliness), re-run each already-merged lane's relevant tests on current main, then review/merge the pending lanes incrementally and ship. Record what you re-verified in the round log so the next successor inherits evidence, not assumptions.
- Why: Coordinator death destroys process evidence, not code; the finisher's first job is to re-establish which claims about main are actually proven before adding more.

## [pm-017] Sibling lanes that both document a shared surface will conflict in prose, not code

- Trigger: Finishing a round where parallel lanes each updated the same spec table, capability doc comment, or support matrix to describe their own addition.
- Pattern: Code merges cleanly because the lanes touched disjoint files, but the shared documentation surface conflicts — each lane rewrote the same paragraph/row from the same base. Resolving by taking either side silently drops the other lane's documented behaviour (or resurrects a refusal wording the other lane deliberately replaced), and no test catches prose loss.
- Do instead: Resolve prose conflicts by union: keep each lane's new facts, and where both edited the same sentence, take the newer semantics from the lane that changed the behaviour. Then re-read the merged paragraph as a whole for coherence, and run the affected packages' tests on main before shipping. Note the manual resolution in the round record so the next audit knows the paragraph was hand-merged.
- Why: Documentation of a shared surface is shared state; parallel lanes serialize through it even when their code never meets, and conflict resolution is a semantic merge, not a pick-one.

## [pm-018] Blind version-bump replacement rewrites historical version mentions; diff size vs last bump is the tell

- Trigger: Bumping a release version by search-replacing the old version string across the known version-bearing files.
- Pattern: The same files also carry historical annotations (a feature note naming the release it landed in) recording when something landed. A blanket replace silently rewrites history to the new version, and nothing fails — tests assert only current-version references. It recurs because each bump starts from the file list, not from reading the hunks.
- Do instead: After replacing, read every hunk, and compare the diff stat against the previous bump commit: identical file set with a larger line count means a historical mention (or a genuinely new current reference) was caught — adjudicate each extra hunk and restore historical annotations. Grep the whole tree for the old version first and classify hits (current reference vs history vs artifact) before touching anything; only the current-reference files go in the replace list.
- Why: Version strings are both state and history; the replace cannot tell them apart, but the previous bump's diff shape can.

## [pm-019] A lane claiming prior advisor fixes gets a full-diff re-review, not a narrow one

- Trigger: Finishing a round where a lane's last commit says "advisor conditional fixes" but the advisor verdict itself is not in any record the finisher can read.
- Pattern: Treating the commit message as evidence the lane was reviewed and merging after a skim of the fix commit. The original conditionals, their severity, and whether the fixes match them all died with the previous coordinator; the fix commit can close the letter of a conditional while regressing the feature commit underneath.
- Do instead: Re-review the full lane diff against main as if unreviewed, explicitly verifying each plausible conditional the fix commit claims to close. Record the fresh verdict; only a verdict you can read counts as the lane's review gate.
- Why: Review evidence is a document, not a commit subject; inherited claims without the underlying verdict are unverified state.

## [pm-020] State the worker's workspace authorization explicitly in the dispatch ticket

- Trigger: Dispatching a delegated worker to create its own checkout or worktree and run build, test, and version-control commands in it.
- Pattern: Assuming the authorization is obvious because the coordinator granted it implicitly; the worker hits a generic execution-risk prompt, or its own caution about modifying a tree it just created, stops, and the lane stalls until re-dispatched.
- Do instead: Put the authorization in the ticket up front: which workspace the worker owns, which operations there are pre-authorized (edit, build, test, commit on its branch), and what remains out of scope. A re-dispatch after such a stop restates it rather than just saying continue.
- Why: A delegated worker cannot see the coordinator's intent, only the ticket; unstated authorization reads as no authorization, and the stall costs a full dispatch cycle.
