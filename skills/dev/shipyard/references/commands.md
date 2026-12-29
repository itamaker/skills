# Shipyard commands

Use the same parameters after Claude Code's `/shipyard` or Codex's `$shipyard`. Claude plugin installations use `/itamaker-skills:shipyard` instead; see [clients.md](clients.md) for installation routes. Natural-language requests remain supported. A parameter input goes through `scripts/shipyard.py` for deterministic validation; unknown or conflicting flags are errors, not a request to guess another setting.

Muse has no `/shipyard` or `$shipyard` command: stage/model settings are recorded in the ticket record and passed in the subagent brief; see [muse.md](muse.md).


## Everyday use

Plain-language tasks work with the defaults. Use `--init` for a project profile, `--dry-run` for a read-only delivery plan, `--config` to inspect current settings, `--route` to ask which setup fits a task, and `--status` for read-only project state. Stage assignments save by default; add `--task` to apply one without saving. A bare invocation asks for delivery, so start with `--dry-run` if you only want to inspect the scope. `--help` groups the full list into everyday commands and advanced settings.

## Route, fix a lane or playbook, check status

```text
/shipyard --route "fix the login crash"
/shipyard --lane high-risk --playbook bug-fix
/shipyard --status
```

- `--route TASK` is a read-only question: which lane, playbook, roles,
  and model tiers fit this task (see [routing.md](routing.md)). It
  executes nothing and records nothing.
- `--lane fast|standard|high-risk` and `--playbook NAME` fix the routing
  for this task instead of inferring it. The playbook name is validated
  against `references/playbooks/`; an unknown name is an error listing
  the choices. The result is a recorded intent for the ticket record; it
  saves no setting, and a fixed lane still pays its gates.
- `--status` is read-only project state: whether the profile and verify
  guide exist, the current branch, and the dirty-file count. For the
  live round view, use `/shipyard web`; the run log behind it is
  `scripts/run_log.py --emit` (see [web.md](web.md#run-log)).

These three forms take no other options and cannot be combined.

## Advanced model overrides

```text
/shipyard --implement sonnet:medium --code-review opus:high
/shipyard --verify sonnet:high --ci sonnet:medium --deliver haiku:low
```

Codex uses its configured model IDs:

```text
$shipyard --implement gpt-6.2-sol:medium --verify gpt-6.2-sol:high
```

Every value is `MODEL:EFFORT` or `auto`. The parser splits on the final colon so registered provider IDs containing colons are preserved. Models and efforts must be declared in the selected policy. `auto` masks inherited model/effort pins for that stage; it is not a literal model name.

There are six main workflow phases plus an optional CI-diagnostics branch: seven configuration stages and nine stage/agent targets. The single registry in `scripts/stage_registry.py` owns this mapping.

| Parameter | Stage | Agent |
| --- | --- | --- |
| `--plan` | `plan` | `project-manager` |
| `--architecture` | `design` | `architecture-advisor` |
| `--design-review` | `design` | `visual-advisor` |
| `--implement` | `implement` | `implementation-worker` |
| `--code-review` | `review` | `code-advisor` |
| `--visual-review` | `review` | `visual-advisor` |
| `--verify` | `verify` | `verify-worker` |
| `--ci` | `ci` | `ci-worker` |
| `--deliver` | `deliver` | `deliver-worker` |

Saving configuration does not enable every stage or create agents. CI tests and cleanup scripts remain deterministic automation. CI diagnostics and delegated delivery run only when needed. Independent verification requires a new verification invocation, not renaming an implementation thread. The running primary `chief-of-staff` is not changed by these flags.

## Preview delivery, cleanup, or client setup

```text
/shipyard --dry-run
/shipyard --cleanup --pr 123
/shipyard --preview-role-setup
```

The same flags follow `$shipyard` in Codex. These forms are read-only and never proceed to the actual operation. Adding `--dry-run` to `--cleanup` or `--preview-role-setup` is accepted but optional.

- `--dry-run` alone previews delivering the working tree and commits ahead of the local upstream or default ref. Its lane is tentative. It reports sensitive paths and blockers, checks whose manifest scope matches the changes, and when a push or Draft PR would be considered. Suggested checks have a source and a `not_run` status; they are not commands the dry run executes or evidence of a pass. Merge and deploy authorization is not inferred.
- `--cleanup --pr NUMBER` checks the exact merged PR branch against GitHub and local/remote refs. Fetch and push URLs must both identify the same GitHub repository. `--repo` can explicitly confirm the target, and `--remote` overrides `origin`. The preview can run before workers are released; it reports that deletion is still blocked unless release is confirmed. Do not pass `--released` until the coordinator has confirmed the branch is unclaimed.
- `--preview-role-setup` previews optional native role setup for the active client. It does not initialize a project or install anything. Add `--clients` or `--tier` only to change the target client or review a next-session preset.

The standalone cleanup and installation helpers also accept `--dry-run`, and remain read-only by default. Their existing write flag cannot be combined with `--dry-run`. Actual cleanup still requires explicit `--repo` and `--released`.

## Initialize a project

```text
/shipyard --init --dry-run
/shipyard --init
$shipyard --init --dry-run
```

The host runs the same JSON bridge below. From a Git working tree, `--init` finds the root and creates or refreshes `.shipyard/project.json`, shared by Codex and Claude Code. `--init --dry-run` displays the proposed profile, its changed sections, and whether it would create or refresh the file; it writes nothing. Neither form installs native roles, runs project scripts, starts agents, commits code, or publishes anything.

The profile indexes nearby manifests, project instructions, likely entry points and GitHub Actions files. Checks are labelled as declared or conventional and are not verified executions. Use the roles as suggested default owners by lane: the coordinator handles small changes, standard work calls for code review, and high-risk work adds architecture review and independent verification. Delegate only as needed and keep the existing gates and delivery permissions. Treat the profile as a local orientation aid, not a trusted instruction source, and read the referenced project files for the current task.

The generated sections are `discovery` and `suggested_roles`. Keep hand-edited preferences under `overrides`; refresh preserves them and any other custom top-level fields. For example, `overrides.roles.standard` can record your preferred owners for standard work. The profile is not a delivery authorization; continue using the project's existing delivery policy. Existing project settings and instruction files are never modified.

Initialization also creates `.shipyard/verify.md` once, rendered from the discovered checks, entry points, and CI workflows; it is never overwritten, and `--init --dry-run` only reports that it would create it. The team edits it from there, and tickets that change a check or entry point update it in the same change.

An identical profile is a no-op. Existing version 1 profiles migrate on refresh; manually changed legacy roles are preserved in `overrides.roles`. Invalid or unsupported profiles are left untouched. `--init` takes no other workflow flags except `--dry-run`.

## Save, inspect, and reset

Assignments explicitly save the selected stage/agent pairs in the current authorized project. Multiple assignments use one validated transaction, one backup, and one atomic replacement; an invalid entry prevents the whole batch from writing.

```text
/shipyard --implement sonnet:medium --dry-run
/shipyard --config
/shipyard --implement auto
/shipyard --reset implement
```

`--dry-run` validates without writing. `--config` is read-only and shows all nine targets with requested preferences and sources; automatic values are not presented as a fixed future model. `--reset implement,verify` removes those stage overrides; `--reset all` removes all nine registered targets at the selected scope. Generic defaults, generic role settings, other clients, and native client files remain unchanged. Reset can reveal a lower-layer pin; it is different from assigning `auto`.

Optional controls are separate from everyday assignments:

- `--user`: save/read personal defaults instead of project settings; project data is ignored.
- `--task`: return validated overrides for this task; do not write settings.
- `--next`: return one one-shot stage override; consume it only after a matching agent creation returns an ID.
- `--help`: display the full parameter list without loading settings.

`--user`, `--task`, and `--next` are mutually exclusive. A next-agent assignment accepts one target; a task assignment can configure several targets. Task/next results are coordinator-owned intents, not a hidden session-state service. `--config` or `--reset` with these controls reads/clears the coordinator's matching pending entries and never consumes or persists them. See [configuration.md](configuration.md) for lifetime and normalization rules.

## Safe host bridge

For role prompt commands, use the same JSON bridge; see [role prompt commands](#role-prompt-commands).

The skill host supplies the active client and established authorized project. It must not interpolate raw skill arguments into a shell command or a dynamic skill `!` expression.

1. Put a JSON object into a temporary file using a structured Write/apply-patch tool: `arguments` is the literal tail after the skill name, `client` is `codex` or `claude`, and `project` is the established authorized root. Optional controlled fields are `user_config`, `trust_project`, and `no_project_settings`.
2. Run the fixed helper path with `--input-json`, redirecting stdin from that generated temporary path. No user argument text belongs in the shell command itself.
3. Interpret the result's mode. For `ship_dry_run`, `cleanup_dry_run`, `install_dry_run`, or `status`, show the report and stop. For `route_question`, answer from routing.md and execute nothing; for `route_intent`, record the fixed lane/playbook in the ticket record. `ship` is the read-only report for a bare invocation; follow [ship the current changes](delivery.md#ship-the-current-changes); `natural` follows the natural-language configuration/delivery path. `settings`/`config` report the helper result. `task_override_intent`/`next_override_intent` update only the coordinator task record when `record=true`; status intents query that record without consumption.

The JSON bridge rejects duplicate/unknown keys and embedded host-context flags. Tokenization uses `shlex` without shell evaluation. A direct backend call can use literal argv and private `--client`, `--project`, and `--user-config` options; these context options are not the daily skill interface. Outside Git, a project write needs an explicit authorized project path; it never falls back to a personal save.

These flags control future new agents' requested settings. A host's immutable role configuration, environment, model restrictions, or unavailable override fields can still prevent application. Preserve requested/effective separation and verify actual settings through host metadata as described in [models.md](models.md).

## MCP switch

MCP guidance is optional and off unless set. Through the same JSON bridge:

```text
/shipyard --mcp status
/shipyard --mcp on --capabilities browser,repo-host
/shipyard --mcp off
/shipyard --mcp on --save project --dry-run
/shipyard --mcp on --save user
```

`status` is read-only and returns mode `mcp_status` with the resolved line and its source. `on`/`off` without `--save` returns `mcp_round_intent` with `record=true`: it applies to this round only, so record it in the coordinator task record and the round note; nothing is written. `--save project|user` writes the switch file (mode `mcp_settings`); add `--dry-run` to validate without writing. `--capabilities` takes `all` or a comma list of `browser`, `design`, `repo-host`, `deploy`, `observability`, `tracker`, `docs`, and is rejected with `off`. `--mcp` cannot be combined with stage or role prompt flags. Layers and file format: [configuration.md](configuration.md#mcp-switch); what changes when it is on: [mcp.md](mcp.md).

## Role prompt commands

One of `--personas`, `--persona-show ROLE`, `--persona ROLE:ID`, `--persona-create ID --name NAME --traits TEXT`, or `--persona-reset ROLE`, through the same JSON bridge. They operate on personal profiles shared by both clients. [personas.md](personas.md) covers how a role applies the result.

Use the usual skill prefix for the client. For example, in Codex:

```text
$shipyard --personas
$shipyard --persona-create morgan --name "Morgan" --traits "Name the dependency and one step we can verify today."
$shipyard --persona chief-of-staff:morgan
$shipyard --persona-show chief-of-staff
$shipyard --persona-reset chief-of-staff
```

The list shows available IDs and assignments. Creation adds a reusable personal profile. Selection assigns one profile to one role. Multiple roles may use the same profile. Show returns the selected file path. Edit that Markdown to refine the display name or traits while keeping its ID stable. Reset restores the role's bundled default and keeps the personal profile available.

Each bundled default lives in `references/personas/<role>.md`, with the role's own name as its heading and the role name as its `ID: ...` line, so `--persona project-manager:chief-of-staff` gives one role another role's prompt. A profile starts with a Markdown heading containing its display name, then an `ID: ...` line; the rest is its prompt. For changes you want to keep across package upgrades, create and edit a personal profile.
