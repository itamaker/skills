# Playbook: session handoff

For pausing in-flight work so it can resume later, and for taking over
work another agent or session left behind. The failure mode is the same in
both directions: state that lives only in a conversation, and evidence
that no longer describes the candidate.

Principles usually triggered: verifiable units, prove it on the real
surface.

## Pausing

1. **Stop at a verifiable unit.** Finish or back out the current unit; do
   not leave a half-applied change whose state only the pausing agent
   understands. Uncommitted work is committed to its task branch or
   explicitly discarded, with the user's authorization rules unchanged.
2. **Write the resume note into the ticket record:** objective, lane and
   playbook, exact revision and branch, steps done with their evidence,
   the next step, blockers, and any decision already made that a successor
   might re-litigate. Decisions record their reason, not only their
   outcome.
3. **Name what is unverified.** Checks not run, criteria not yet
   demonstrated, and evidence that a new head would invalidate are listed
   as open, never implied done.

## Resuming

1. **Re-derive state from artifacts, not the note alone.** Read the ticket
   record, then verify the branch, revision, and diff still match it. A
   note describes the past; the repository is the present.
2. **Re-check inherited evidence.** Prior checks and reviews count only
   for the exact revision and environment they ran on. Anything the head
   has moved past is re-run or reported unverified.
3. **Continue the playbook, not the conversation.** Pick up at the first
   incomplete step of the ticket's playbook. Reopening a settled decision
   needs new evidence, stated explicitly.

## Reply

For a pause: where the work stands, the exact revision, and the single
next step. For a resume: what was verified against the artifacts, what
evidence survived, and where work continues.
