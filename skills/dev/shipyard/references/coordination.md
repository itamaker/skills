# Coordination

## Intake and ownership

One primary conversation is the authoritative dispatcher across both clients. Separate clients share an atomic claim service or route assignments through this dispatcher; a text owner field is not a lock. Reconcile the existing ticket, worker, branch, worktree, PR, and pending checks before takeover or retry.

Turn requirements into verifiable tickets. Each needs an owner/coordinator, source, objective, repository/base, allowed files and interfaces, dependencies, acceptance, selected checks with rationale, and delivery authorization. List as dependencies, by name, the steps outside the code that the ticket needs before merge or deploy: a schema migration on a shared environment, a secret or binding, an infrastructure change, another repository's PR that must merge first. Give each one an owner (the user, another session, a worker) and ask for any user step when the ticket starts, not when it is ready to merge. Keep incomplete decisions out of ready work while independent tickets proceed. For a simple task keep this in the conversation; use the project's task records for sustained work. Agree on the source of truth, repository scope, budget/window, and stop conditions before unattended execution.

Use one PM only for a workstream needing sustained decomposition or acceptance tracking. CoS owns portfolio priorities and integration; each PM is the sole writer of its assigned project record. Workers report through their coordinator and preserve everyone else's changes.

When the subagent tool accepts a model or effort, resolve them before dispatch with [models.md](models.md), passing the actual stage and canonical agent name from `stage_registry.py`, and record stage, agent, requested choice, reason, host constraints, and observed effective choice in the ticket. When it accepts neither, use the host default and keep no record. Respect user pins and budget limits; choosing a cheaper model never waives required acceptance or independent verification.

## Dispatch and milestones

When proposing to replace a subordinate in ask mode, follow the [60-second replacement window](replacement-window.md). Notify the user, keep independent work moving and resolve the decision before handing off the affected ticket.

Before dispatching a ticket, check open PRs and recently pushed branches, including other sessions', for work on the same files or feature; build on that work instead of redoing it, and tell its owner. Parallel ticket branches in one repository need separate worktrees/checkouts. Otherwise serialize their checkout, edits, tests, commits, and pushes. Specify ownership before dispatch; coordinate shared interfaces before dependent edits. Workers implement one active milestone at a time and do not dispatch PMs or implementation workers.

Choose independently reviewable behavior slices, usually 30–90 minutes of active work. Each has acceptance, dependencies, a reviewer, and a checkpoint. When remote delivery is authorized, publish a Draft PR at the first meaningful verified slice after applicable reviews; update the same PR at later verified checkpoints. After 60 minutes without a publishable checkpoint, return diff, checks, blocker, and next slice; do not make empty commits to satisfy a timer.

Track `draft -> ready -> running -> review -> done`, with `blocked` and its reason available from active states. Under a [delivery policy](delivery.md#standing-delivery-policy) that deploys, `done` also requires the deploy confirmation in [delivery.md](delivery.md#deploy-and-confirm). Merge dependent PRs across repositories in dependency order, each after its prerequisites are confirmed. An early Draft PR leaves the ticket running. Review starts when all planned work and evidence are ready; done requires acceptance and the authorized delivery outcome. Checkpoint revision, worktree, branch, PR, checks, findings, and next action before interruption.

## Reviews and acceptance

The change's lane (see the skill's Lanes section) decides which gates apply. Within it, CoS schedules only applicable gates:

- Architecture before consequential shared-interface, data-model, or migration decisions.
- Impeccable before each agent's UI implementation; independent visual advice after design direction and rendered implementation when visual judgment is material.
- Code review after relevant checks and before consequential PR publication/updates.
- A focused advisor when targeted investigation leaves a consequential failure unresolved.

Workers return evidence and release their slot before waiting on review when possible. Reuse a review only when the question and covered evidence remain unchanged. Record why a gate was skipped instead of consulting every advisor by default.

PM (or CoS without a PM) accepts each criterion with revision-specific evidence and distinguishes passed, failed, and unverified. CoS checks integration before final delivery. For authentication, payments, destructive migrations, or critical user journeys, assign independent functional verification to a new `verify-worker` invocation (or independent CoS/PM verification); an author's self-test is not independent verification. Use `ci-worker` only for scoped pipeline/infrastructure failures and `deliver-worker` only for an authorized delegated delivery operation. These available roles are not permanent background workers.

Continue already approved ready work within the budget. Preserve blocked work and proceed with independent work. A skill/configuration is not an unattended runner: verify the actual session/scheduler and access before claiming continuous execution.

## Continuous rounds

When the user asks for development to keep going without check-ins, the coordinator runs round after round from the ready queue and the user's stated roadmap. A turn ends only at one of these:

- a blocker only the user can clear (a credential, an account step, a missing decision);
- a decision only the user can make, asked once with your recommendation;
- an empty ready queue, reported with what would make the next ticket ready.

Waiting is not one of them. While CI, a deploy or a worker runs, keep the turn: poll status at a bounded interval, review or prepare the next ticket meanwhile, and act on the result in the same turn. A host that can schedule a wake-up for the coordinator may use one instead of polling. Settle reversible choices yourself and note them in the PR. Report only results worth seeing, blockers and decisions, and keep the ticket board current so progress needs no message.

If the host limits you to one push branch, keep each ticket in its own commits, say in the PR which commits belong to which ticket, and merge only when every ticket in it is accepted.

## Round close: lessons harvest

Before marking a round done, the coordinator records the round's outcomes in the [role scorecard](scorecard.md) and acts on its report. Then it runs a lessons harvest, including each scorecard trigger as a candidate, from the round's own artifacts — worker final reports, advisor verdicts (especially CONDITIONAL blockers), test logs, failures, and stalls. For each candidate, state the trigger, the general pattern, and what to do instead; candidates that are project-specific are dropped on the spot, not filed. The coordinator owns merging accepted lessons into the per-role files in [lessons.md](lessons.md), assigning each new lesson its stable id and added date; only the coordinator writes those files. Append the harvest to the round's own record: lessons added, lessons retired, and candidates dropped as project-specific.
