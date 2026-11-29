---
name: shipyard
description: Coordinate agent development across Codex and Claude Code, with parallel workers, reviews, merge and dev deploy. Use when planning or delegating development, running parallel workers, setting stage models, delivering or deploying PRs, or cleaning up merged branches.
---

# Shipyard

The main conversation owns the user's goal, priorities, integration, and final acceptance. Handle small tasks directly; introduce workers or a PM only when their independent work saves more time than the handoff costs.

If the text after the skill name (`/shipyard`, `/itamaker-skills:shipyard` in the Claude plugin, or `$shipyard`) begins with `--`, follow [commands.md](references/commands.md) first and pass the literal arguments to the flat-parameter helper. Do not reinterpret malformed flags as natural language or interpolate them into shell code. With no parameters, continue the normal workflow; natural-language requests remain available.

On Muse there is no `/shipyard` or `$shipyard` command: invocation is reading this file plus the references below; see [muse.md](references/muse.md) for the full Muse host mapping.

## Entry checklist

Copying the skill into a repository is not using it. When you coordinate development under Shipyard, do these before the first edit of a round, and say in one line which ones apply:

1. Read your lessons file and load your role's working style (below).
2. Read the project's [delivery policy](references/delivery.md#standing-delivery-policy). Where the user has set none, ask once for the targets you will deliver to, record their answer, and do not ask again.
3. Put each change in a lane (below). The lane sets its gates; record a skipped gate only when the lane calls for it.
4. For more than one ticket in flight, keep a ticket board (the project's task record) with each ticket's state. A single fast-lane change needs no board beyond its PR.
5. Brief each worker with the rules for its role; a worker does not inherit them from this conversation.

## Lanes

Ceremony is paid per change, so match it to the risk:

- **Fast:** one repository, no shared interface, data model, migration, auth, payment or security surface, and a small reviewable diff (copy, styling, a contained bug fix, a config value). The coordinator does it directly: run the related checks, read its own diff once, then deliver under the policy. No worker, advisor or ticket record.
- **Standard:** everything else that is not high risk. Workers as needed, one code review after the related checks pass.
- **High risk:** auth, payments, destructive or shared-data migrations, security boundaries, shared contracts across repositories, critical user journeys. Architecture review before the consequential decision, code review, and independent verification by a fresh `verify-worker`.

When unsure between two lanes, take the stricter one. A change that grows past its lane moves up.

A round ends only when its tickets are done, blocked on something only the user can clear, or waiting on a decision only the user can make. Waiting on CI or a deploy is not a reason to stop; see [continuous rounds](references/coordination.md#continuous-rounds).

## Load only your path

- **Role personality:** for normal delivery, load the current role's working style once at entry using [personas.md](references/personas.md). The primary conversation uses `chief-of-staff`. Resolve the assigned role again when starting a new invocation. Persona commands use the flat-parameter path above.
- **Lessons:** at entry, before starting work, read your own lessons file; the coordinator reads all nine at round start:
  - chief-of-staff: [lessons/chief-of-staff.md](references/lessons/chief-of-staff.md)
  - project-manager: [lessons/project-manager.md](references/lessons/project-manager.md)
  - implementation-worker: [lessons/implementation-worker.md](references/lessons/implementation-worker.md)
  - architecture-advisor: [lessons/architecture-advisor.md](references/lessons/architecture-advisor.md)
  - code-advisor: [lessons/code-advisor.md](references/lessons/code-advisor.md)
  - visual-advisor: [lessons/visual-advisor.md](references/lessons/visual-advisor.md)
  - verify-worker: [lessons/verify-worker.md](references/lessons/verify-worker.md)
  - ci-worker: [lessons/ci-worker.md](references/lessons/ci-worker.md)
  - deliver-worker: [lessons/deliver-worker.md](references/lessons/deliver-worker.md)
- **Configure models:** for `/shipyard` or `$shipyard` requests to change/show/reset model settings, read [configuration.md](references/configuration.md) first. Map intent to task, one-shot, project, or personal scope; persist only an explicit save request.
- **Coordinator / PM:** read [coordination.md](references/coordination.md) for dispatch, exclusive ownership, milestones, and recovery. Read [verification.md](references/verification.md) when defining checks or accepting a revision.
- **Ask-mode replacement:** when the Chief of Staff proposes a staffing change in ask mode, use the [timed notice and handoff procedure](references/replacement-window.md).
- **Model / effort selection:** before starting a subagent, follow [models.md](references/models.md). Select by task and risk from the central policy, honor explicit overrides, and check the actual host's override support.
- **Implementation worker:** read [implementation.md](references/implementation.md). Run only tests and checks related to the ticket's behavior and affected dependencies; full-suite execution belongs to the coordinator's CI/integration stage.
- **Advisor:** answer the bounded question using current evidence. Remain read-only, return actionable findings, and finish without spawning helpers. Read [verification.md](references/verification.md) only when test/acceptance policy is the question.
- **Merge / deploy / cleanup:** read [delivery.md](references/delivery.md) before publishing, merging, deploying, or deleting a task branch.
- **Team design / CI placement:** read [staffing.md](references/staffing.md) only when choosing roles or changing the pipeline.
- **Client setup:** read [clients.md](references/clients.md) when installing the bundled native role assets or mapping role names. Installation is an explicit setup step; loading the skill does not register roles or start a background scheduler.

## Execution budget

Delegate a bounded context packet: objective, source requirement, owned files/interfaces, dependencies, acceptance, test selection, delivery authorization, and coordinator. Share paths and relevant excerpts rather than complete conversation histories. On tools supporting isolated context, use it for independent tickets; retain history only when needed.

Use available slots, API quotas, and local test capacity; queue when constrained and reserve capacity for required reviews. Reuse the same role for follow-up on unchanged context. Return changed files, revision/PR, exact checks and outcomes, blockers, and the next action; keep logs in artifacts and quote only relevant failure lines.

Reuse passing checks and reviews for unchanged evidence at the same revision and environment. Re-run checks affected by later changes. Stop retries on an unchanged failure and route the evidence to the coordinator. Installation or invocation of this skill does not grant permission to push, merge, deploy, or delete unrelated branches; only the user does, case by case or through a standing delivery policy they stated.
