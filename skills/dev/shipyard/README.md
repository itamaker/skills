# Shipyard

**A development workflow for Codex and Claude Code.** Give the agent a task in plain language. Shipyard keeps ownership clear, scales review to the risk of the change, and checks the evidence before delivery. Small fixes stay with one agent; larger changes can use independent implementation, review, and verification.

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

Use the same arguments with each command. See the [installation guide](references/clients.md) for the Claude plugin, cloud sessions, and optional native roles.

### A first run

1. **Initialize a repo (optional):** `/shipyard --init` saves a project profile with likely entry points, available checks, and suggested role ownership. Add `--dry-run` to preview the profile without writing it. Re-running initialization preserves your overrides.
2. **Describe the work:** for example, “Shipyard: fix duplicate items on refresh. Keep the public API unchanged and verify the refresh flow.” No model, persona, or role settings are required.
3. **Preview delivery:** `/shipyard --dry-run` shows the working tree, unpushed commits, suggested checks, and blockers. It does not run the checks or publish anything.
4. **Deliver when ready:** bare `/shipyard` is a request to commit, push a task branch, and open or update a Draft PR once the required checks pass and delivery is authorized. It is **not** a preview. Merge and deploy require separate authorization or a [standing delivery policy](references/delivery.md#standing-delivery-policy).

## What Shipyard does

| Change | Default workflow |
| :--- | :--- |
| Small and isolated | The coordinator makes the change and runs the relevant checks. |
| Standard | Add code review and delegate implementation only if it helps. |
| High risk | Review the design before editing, then add code review and independent verification. |

Shipyard does not infer permission to merge, deploy, or delete from a model or role setting. A suggested check is not a passing check. Evidence is reused only for the same revision and environment.

## Optional tools

| Need | Start with |
| :--- | :--- |
| Inspect active model settings | `/shipyard --config` |
| See the current run | `/shipyard web` for a local view or a static cloud snapshot |
| Preview optional client roles | `/shipyard --preview-role-setup` for the active client; separate from project init |
| Preview cleanup for a merged branch | `/shipyard --cleanup --pr 123` |
| Change a model, role profile, or MCP setting | [Command reference](references/commands.md) |

Per-stage models, personal profiles, and MCP are optional. The defaults work without configuring them. Profiles affect working style, not permissions, review requirements, or acceptance criteria.

<details>
<summary>See an example workflow</summary>

![Illustrative animation of the Shipyard workflow](./assets/shipyard-demo.gif)

[Watch the MP4](./assets/shipyard-demo.mp4). This is an illustration, not a screen recording.

</details>

## Reference

- [Commands and configuration](references/commands.md)
- [Role responsibilities](references/roles/README.md)
- [Verification and CI](references/verification.md)
- [Playbooks by task type](references/playbooks/README.md), [engineering principles](references/principles.md), [code standards](references/code.md), [writing standards](references/writing.md), and [routing](references/routing.md)
- [Delivery, merge policy, and branch cleanup](references/delivery.md)
- [Client setup](references/clients.md)
