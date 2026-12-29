# Shipyard

**Agent delivery with an owner.** Shipyard coordinates scoped development
across Claude Code and Codex: one owner for every task, review scaled to
the risk of the change, a model and effort for every stage, and delivery
that never goes past what you authorized.

Give the agent a task in plain language. Small fixes stay with one agent;
larger changes get independent implementation, review, and verification.
Shipyard governs the whole path: who does the work, in what order, how the
code is written, and what evidence acceptance requires.

## How it works

Four layers, each answering a different question:

| Layer | Question it answers |
| :--- | :--- |
| **Lanes** | How much ceremony does this change pay? Fast, standard, or high risk, by blast radius. |
| **Playbooks** | In what order does this kind of task run? Seventeen task types, from bug fix to landing a stack. |
| **Principles and standards** | How is the work judged and written? Engineering principles, numbered code standards, writing standards. |
| **Roles and tickets** | Who does it, within what bounds? Bounded briefs, exclusive ownership, evidence-based acceptance. |

Delivery stays inside your authorization. Shipyard does not infer
permission to merge, deploy, or delete from a model or role setting. A
suggested check is not a passing check, and evidence is reused only for
the same patch and environment.

## Start here

Install Shipyard using one route:

```bash
npx skills@latest add itamaker/skills --skill=shipyard
```

| Client | Command |
| :--- | :--- |
| Claude Code, direct skill installation | `/shipyard` |
| Claude Code, plugin installation | `/itamaker-skills:shipyard` |
| Codex | `$shipyard` |

Use the same arguments with each command. See the
[installation guide](references/clients.md) for the Claude plugin, cloud
sessions, and optional native roles. Python 3.11+ runs the helpers.

### A first run

1. **Initialize a repo (optional):** `/shipyard --init` saves a project
   profile with likely entry points, available checks, and suggested role
   ownership, and creates `.shipyard/verify.md`, the project-local guide
   to proving a change. Add `--dry-run` to preview without writing.
   Re-running preserves your overrides and never overwrites the guide.
2. **Describe the work:** for example, "Shipyard: fix duplicate items on
   refresh. Keep the public API unchanged and verify the refresh flow."
   No model, persona, or role settings are required. Unsure which setup
   fits? Ask, and Shipyard routes by lane, playbook, and roles.
3. **Preview delivery:** `/shipyard --dry-run` shows the working tree,
   unpushed commits, suggested checks, and blockers. It does not run the
   checks or publish anything.
4. **Deliver when ready:** bare `/shipyard` is a request to commit, push a
   task branch, and open or update a Draft PR once the required checks
   pass and delivery is authorized. It is **not** a preview. Merge and
   deploy require separate authorization or a
   [standing delivery policy](references/delivery.md#standing-delivery-policy).

The [guide](references/guide.md) walks one real task from init to round
close, including the overnight variant.

## Lanes

Ceremony is paid per change, so it matches the risk:

| Lane | For | Default workflow |
| :--- | :--- | :--- |
| Fast | Small, isolated, no shared interface | The coordinator makes the change, runs related checks, reviews its own diff. |
| Standard | Everything else that is not high risk | Workers as needed, one code review after checks pass. |
| High risk | Auth, payments, migrations, security boundaries, shared contracts | Architecture review first, a multi-model review panel, independent verification by a fresh worker. |

Tests follow the same economy: the affected set by default, the full
suite for high-risk changes, production deploys, and nightly runs. See
[verification](references/verification.md).

## Playbooks

A lane sets the gates; a playbook sets the order of work inside them.
The coordinator matches each ticket to at most one and copies its steps
into the ticket record.

Bug fix, perf, feature, refactoring, investigation, session handoff,
bakeoff, eval, formal verification, hillclimb, runtime forensics, trace
forensics, visual parity, PR shepherd, land a stack, multi-phase plan,
autopilot. The index and selection rules are in
[references/playbooks](references/playbooks/README.md).

## How code is written

Shipyard governs the code, not only the process:

- [Engineering principles](references/principles.md): twelve judgment
  rules with the triggers that activate them. Workers report only the
  principles that changed a decision.
- [Code standards](references/code.md): eighteen numbered rules covering
  shape, logic, comments, tests, and diff hygiene, with
  [language extensions](references/code-languages.md) for TypeScript,
  Go, Python, Swift, and Rust. Review findings cite rule numbers.
- [Writing standards](references/writing.md): commit messages, PR
  bodies, reports, and documentation.

A project's own stated rules, formatter, and linter always win; the
standards fill the silence so style is not improvised per ticket.

## Roles and models

Nine roles, each with a fixed contract for what it receives, may do, must
verify, and returns: chief of staff, project manager, architecture
advisor, visual advisor, implementation worker, code advisor, verify
worker, CI worker, deliver worker. Profiles change working style, never
permissions or gates.

Every stage takes a model and effort (`MODEL:EFFORT` or `auto`), set per
project or per invocation:

```text
/shipyard --implement sonnet:medium --code-review opus:high
/shipyard --config
```

Role assets for both clients are generated from one canonical source, so
the Claude and Codex copies cannot drift.

## Learning loop

Each round closes with a role scorecard (first-pass rate, rework,
escaped defects) and a lessons harvest. A correction that appears twice
must become structure (a lint, a check, a contract field), not another
paragraph. Changes to Shipyard itself go through the
[eval playbook](references/playbooks/eval.md): measured behavior change,
blinded, or revert.

## Optional tools

| Need | Start with |
| :--- | :--- |
| Ask which setup fits a task | `/shipyard --route "<task>"` |
| Fix the lane or playbook | `/shipyard --lane high-risk --playbook bug-fix` |
| Read-only project state | `/shipyard --status` |
| Inspect active model settings | `/shipyard --config` |
| See the current run | `/shipyard web` for a local view or a static cloud snapshot |
| Preview optional client roles | `/shipyard --preview-role-setup` for the active client; separate from project init |
| Preview cleanup for a merged branch | `/shipyard --cleanup --pr 123` |
| Change a model, role profile, or MCP setting | [Command reference](references/commands.md) |

Per-stage models, personal profiles, and MCP are optional. The defaults
work without configuring them.

<details>
<summary>See an example workflow</summary>

![Illustrative animation of the Shipyard workflow](./assets/shipyard-demo.gif)

[Watch the MP4](./assets/shipyard-demo.mp4). This is an illustration, not a screen recording.

</details>

## Reference

- [Guide: a first real task](references/guide.md)
- [Routing: which setup fits](references/routing.md)
- [Playbooks by task type](references/playbooks/README.md)
- [Engineering principles](references/principles.md)
- [Code standards](references/code.md) and [language extensions](references/code-languages.md)
- [Writing standards](references/writing.md) and [communication moves](references/communication.md)
- [Role responsibilities](references/roles/README.md)
- [Coordination](references/coordination.md) and [verification and CI](references/verification.md)
- [Delivery, merge policy, and branch cleanup](references/delivery.md)
- [Automation: intake triage](references/automation.md)
- [Commands and configuration](references/commands.md)
- [Client setup](references/clients.md)
