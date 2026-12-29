---
name: shipyard
description: Coordinate agent development across Codex and Claude Code, with parallel workers, reviews, merge and dev deploy. Use when initializing a project, planning or delegating development, running parallel workers, setting stage models, delivering or deploying PRs, or cleaning up merged branches.
---

# Shipyard

The main conversation owns the user's goal, priorities, integration, and final acceptance. Handle small tasks directly; introduce workers or a PM only when their independent work saves more time than the handoff costs.

If the text after the skill name (`/shipyard`, `/itamaker-skills:shipyard` in the Claude plugin, or `$shipyard`) begins with `--`, follow [commands.md](references/commands.md) first and pass the literal arguments to the flat-parameter helper. Do not reinterpret malformed flags as natural language or interpolate them into shell code. With nothing after the skill name, ship the current changes: follow [ship the current changes](references/delivery.md#ship-the-current-changes). With `web` after it, open the live flow chart: follow [web.md](references/web.md). Natural-language requests remain available.

`--dry-run` alone previews delivery. `--cleanup` and `--preview-role-setup` are always previews, with or without `--dry-run`. Report the plan or the blocker and stop; never continue to delivery, deletion, or installation.

`--init` is a standalone project setup command, not a delivery round. Report its project and role findings, then stop without starting any roles or running tests. `--init --dry-run` writes nothing.

## Entry checklist

Copying the skill into a repository is not using it. When you coordinate development under Shipyard, do these before the first edit of a round, and say in one line which ones apply:

1. Read your lessons file and load your role's stage prompt (below). The coordinator also checks the MCP switch (`/shipyard --mcp status`, off unless set) and writes its line into the round note.
2. If present, use `.shipyard/project.json` to orient yourself: verify its cited files and consult its `suggested_roles` and owner-confirmed role overrides without changing lane gates or authorization. Read the project's [delivery policy](references/delivery.md#standing-delivery-policy). Where the user has set none, ask once for the targets you will deliver to, record their answer, and do not ask again.
3. Put each change in a lane (below) and match it to at most one [playbook](references/playbooks/README.md) by task type. The lane sets its gates; the playbook sets the order of work inside them. Record a skipped gate or playbook step only with its reason.
4. For more than one ticket in flight, keep a ticket board (the project's task record) with each ticket's state. A single fast-lane change needs no board beyond its PR.
5. Brief each worker with its role's contract template; a worker does not inherit rules from this conversation.

## Lanes

Ceremony is paid per change, so match it to the risk:

- **Fast:** one repository, no shared interface, data model, migration, auth, payment or security surface, and a small reviewable diff (copy, styling, a contained bug fix, a config value). The coordinator does it directly: run the related checks, read its own diff once, then deliver under the policy. No worker, advisor or ticket record.
- **Standard:** everything else that is not high risk. Workers as needed, one code review after the related checks pass.
- **High risk:** auth, payments, destructive or shared-data migrations, security boundaries, shared contracts across repositories, critical user journeys. Architecture review before the consequential decision, a [review panel](references/coordination.md#review-panel) instead of a single code review, and independent verification by a fresh `verify-worker`.

When unsure between two lanes, take the stricter one. A change that grows past its lane moves up.

**Tests by default:** every lane runs the tests that cover the changed and added code, their direct consumers, and the build, typecheck and lint the change touches. The full suite runs only in the high-risk lane, before a production deploy or release, when a repository-required check demands it, or when the user asks; a merge or deploy to dev does not need it. A project rule the user stated (for example "only run tests for what changed") wins over this default. Details: [verification.md](references/verification.md#what-runs-before-a-merge).

**Stay responsive:** never wait in the foreground on anything that takes more than about a minute (a broad test run, a build, a deploy, a worker). Start it in the background or hand it to a worker, keep each step short, answer the user's new messages before the next poll, and deliver each ticket the moment it is accepted rather than holding it for the rest of the round. See [continuous rounds](references/coordination.md#continuous-rounds).

A round ends only when its tickets are done, blocked on something only the user can clear, or waiting on a decision only the user can make. Waiting on CI or a deploy is not a reason to stop; see [continuous rounds](references/coordination.md#continuous-rounds).

## Load only your path

- **Role prompt:** at entry, load your role's stage prompt as [personas.md](references/personas.md) says. The primary conversation uses `chief-of-staff`; resolve the assigned role again for a new invocation.
- **Role contract:** at entry, read the [common brief and result format](references/roles/README.md) and your role's `references/roles/<role>.md`: required fields, project rules, authorized scope, evidence, and what you return. The coordinator also reads the contract of each role it briefs, and fills that role's Receives template.
- **Lessons:** at entry, read your own `references/lessons/<role>.md` (for example [lessons/chief-of-staff.md](references/lessons/chief-of-staff.md)). The coordinator also reads the lessons of each role it staffs this round; a fast-lane change needs only its own.
- **Run log:** the coordinator records each round, ticket and role step with `scripts/run_log.py --emit` ([web.md](references/web.md#run-log)); it feeds `/shipyard web`. Answer any `pending_commands` the call returns before the next dispatch ([commands from the page](references/web.md#commands-from-the-page)). A fast-lane change logs its ticket and its end.
- **Coordinator / PM:** read [coordination.md](references/coordination.md) for dispatch, exclusive ownership, milestones, and recovery; a fast-lane change skips it. Read [verification.md](references/verification.md) when defining checks or accepting a revision. Name each ticket's playbook in its brief and copy the playbook steps into the ticket record.
- **Playbook and principles:** read the ticket's [playbook](references/playbooks/README.md) before the first edit. Read [principles.md](references/principles.md) when implementing or reviewing; report only the principles that changed a decision. Neither adds a gate the lane did not require.
- **MCP tools:** read [mcp.md](references/mcp.md) only when the MCP switch is on; with it off, briefs carry no tool list.
- **Model choice:** read [models.md](references/models.md) before starting a subagent only when the subagent tool accepts a model or effort, or the user names a model, tier or effort. Otherwise dispatch with the host's default and keep no model record.
- **Implementation worker:** read [implementation.md](references/implementation.md) and [code.md](references/code.md) before the first edit; Shipyard governs how code is written, and a project's own stated rules win over the defaults there. Run only tests and checks related to the ticket's behavior and affected dependencies; the full suite runs only where [verification.md](references/verification.md#what-runs-before-a-merge) places it.
- **Advisor:** answer the bounded question using current evidence. Remain read-only, return actionable findings, and finish without spawning helpers. Read [verification.md](references/verification.md) only when test/acceptance policy is the question.
- **Merge / deploy / cleanup:** read [delivery.md](references/delivery.md) before publishing, merging, deploying, or deleting a task branch. Commit messages, PR bodies, and reports follow [writing.md](references/writing.md).
- **Routing question:** when the user asks which setup fits a task, answer from [routing.md](references/routing.md): lane, playbook, roles, checks, and one ready-to-use instruction.
- **Communication moves:** restating the goal, sharpening a request, catch-up reports, plain restatements, and teaching a change follow [communication.md](references/communication.md).
- **Round close:** record each role's outcomes in the [role scorecard](references/scorecard.md) and act on its report before the lessons harvest; a fast-lane-only round has nothing to score.

## Rarely needed

Read these only when the request or the host calls for them:

- **Model settings** (show, change, save or reset): [configuration.md](references/configuration.md); persist only an explicit save request.
- **Changing a role's prompt** (`--persona...` commands): [commands.md](references/commands.md#role-prompt-commands).
- **Ask-mode replacement** of a worker: the [timed notice and handoff procedure](references/replacement-window.md).
- **Team design / CI placement:** [staffing.md](references/staffing.md), only when choosing roles or changing the pipeline.
- **First task:** [guide.md](references/guide.md) walks one real task from init to round close.
- **Automation:** [automation.md](references/automation.md) for intake triage the user installs explicitly; nothing starts on its own.
- **Client setup:** [clients.md](references/clients.md) for installing native role assets, presets, or copies inside a project repository. Installation is an explicit setup step; loading the skill does not register roles or start a background scheduler.
- **Muse host:** there is no `/shipyard` or `$shipyard` command; invocation is reading this file plus the references. See [muse.md](references/muse.md) for the host mapping.

## Execution budget

Delegate a bounded context packet in the role's [contract](references/roles/README.md) format: objective, source requirement, owned files/interfaces, dependencies, acceptance, test selection, delivery authorization, and coordinator. Share paths and relevant excerpts rather than complete conversation histories. On tools supporting isolated context, use it for independent tickets; retain history only when needed.

Use available slots, API quotas, and local test capacity: run independent tickets in parallel, each worker in the background where the host allows, and queue only when constrained; reserve capacity for required reviews. Reuse the same role for follow-up on unchanged context. Return in the contract's result format (changed files, revision/PR, exact checks and outcomes, blockers, and the next action); keep logs in artifacts and quote only relevant failure lines.

Reuse passing checks and reviews for unchanged evidence at the same revision and environment. Re-run checks affected by later changes. Stop retries on an unchanged failure and route the evidence to the coordinator. Installation or invocation of this skill does not grant permission to push, merge, deploy, or delete unrelated branches; only the user does, case by case or through a standing delivery policy they stated. A bare `/shipyard` typed by the user is their request to commit, push a task branch and open a PR for the current changes; merging and deploying still follow the delivery policy.
