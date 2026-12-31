# Client installation and roles

Shipyard is published from `itamaker/skills/skills/dev/shipyard` in the stable skill catalog and Claude Code plugin. Pick one installation route. The repository's Claude plugin exposes `/itamaker-skills:shipyard`; a direct skill installation exposes `/shipyard` in Claude Code and `$shipyard` in Codex. Both accept the same parameters. See the [Claude plugin command convention](https://code.claude.com/docs/en/plugins).

For the optional native roles, choose a direct global skill installation instead of the Claude plugin: the bundled role templates reference user-global skill paths. Install the skill directly:

```bash
npx skills@latest add itamaker/skills --skill=shipyard
```

Select **Global** installation scope and the clients you use when asked. For setup with `--client both`, select both Codex and Claude Code. Project scope does not satisfy the native adapters' user-global paths. Codex's personal entry is `~/.agents/skills/shipyard/SKILL.md`; Claude's is `~/.claude/skills/shipyard/SKILL.md`. For noninteractive installs, explicitly add `-g` as well as your client selections; `--yes` alone defaults to project scope. For a maintainer checkout, the repository's `scripts/link-skills.sh` links all eligible skills, including this one, into both directories; inspect existing links before running it because that script replaces existing destinations. An existing symlink is replaced; a real directory or file is first moved to a `skills-backups` directory next to that skills directory (for example `~/.claude/skills-backups/`), and the script prints where. Pick one installation route to avoid duplicate skill discovery.

Publication and installation are managed by the skills repository. Native role sources are part of this skill, not a separate dotfiles dependency. Installing the Claude plugin makes the skill available; native role installation remains an explicit setup step through the direct global route above.

## Install at session start instead of vendoring

The bundled Claude and Codex role assets are generated from one
canonical source (`assets/role-assets.json` via
`scripts/generate_role_assets.py`); edit the source and regenerate, and
the test suite fails on drift. Never hand-edit one client's copy.

Cloud sessions read skills from the repository's `.claude/skills`. Rather than committing a copy there, install the latest release when each cloud session starts, so the repository never holds a copy that drifts. In `.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [
      {"matcher": "startup", "hooks": [{"type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/install-shipyard.sh"}]}
    ]
  }
}
```

And `.claude/hooks/install-shipyard.sh` (executable):

```bash
#!/usr/bin/env bash
# Install the latest Shipyard from itamaker/skills in cloud sessions only;
# local machines already have it from the plugin or ~/.claude/skills.
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0
cd "$CLAUDE_PROJECT_DIR" || exit 0
# Stdout of a SessionStart hook enters Claude's context, so send the log to stderr.
npx -y skills@latest add itamaker/skills --skill shipyard -a claude-code -y --copy >&2 && exit 0
echo "Shipyard install failed; continuing without it" >&2
exit 1
```

Add `.claude/skills/shipyard/` and `skills-lock.json` to `.gitignore`. The hook needs network access to npm and GitHub; when it fails, the hook exits 1, which does not block the session: it starts without the skill, and Claude Code shows the hook failure with the install log. After a successful install the log is in Claude Code's debug log.

## Copies inside a project repository

Where a project must vendor the skill instead, for example under `.claude/skills/shipyard`, the copy drifts the moment the source changes, so treat it as a pinned release:

- Copy the whole skill folder from one source commit, and name that commit in the commit message or PR that adds or updates the copy.
- Update every vendored copy of a project together, from the same source commit.
- After copying, diff the copy against the source and confirm there are no unexpected differences before using it. Do not sync with a delete mode and a filter set you have not dry-run.
- Do not edit a vendored copy in place; change the source and copy again.

## Muse

Muse needs no native role install and no native install step. Skills load directly from `~/workspace/custom-skills/` and `~/.agents/skills/`, which a daily sync from the repository keeps current. Nothing is written under `~/.codex` or `~/.claude` for Muse. The Codex/Claude native role setup below does not apply to Muse.

`install_clients.py --client muse` is a reporting no-op: it prints the same report in preview and with `--apply`, writes nothing, and exits 0.

```bash
python3 ~/.agents/skills/shipyard/scripts/install_clients.py --client muse
```

`--client both` still means Codex and Claude Code only; Muse is never included in `both`. See [muse.md](muse.md) for the full Muse host mapping.

## Optional native role setup

To add personality loading to previously installed native roles, update the skill, preview and apply the native setup below, then start a new session. Subsequent personality switches read the selected Markdown at runtime and require no reinstall.

The skill is self-contained: `assets/codex` and `assets/claude` own the native role templates and optional launch configuration; `assets/model-policy.json` centralizes model/effort choices. The old `dot_codex` and `dot_claude` source directories are retired from dotfiles. Do not load all assets into context during ordinary work.

After globally installing the skill, preview then explicitly apply its native configuration:

```bash
python3 ~/.agents/skills/shipyard/scripts/install_clients.py --client both --dry-run
python3 ~/.agents/skills/shipyard/scripts/install_clients.py --client both --apply
```

For a Claude-only installation, run the same script from `~/.claude/skills/shipyard` with `--client claude`. The installer backs up changed named destinations, preserves unrelated/global settings, and only installs the package's nine roles and optional launch files. Install scripts do not run on ordinary skill invocation. The native installer targets Linux/macOS and uses POSIX filesystem protection. Python 3.11+ is required for the Codex launcher; cleanup needs Python 3, Git and authenticated `gh`.

Launch the configured primary session:

```bash
~/.codex/chief-of-staff
claude --settings ~/.claude/chief-of-staff.settings.json --agent chief-of-staff
```

The default installation leaves model/effort unpinned so supported hosts can apply task-level choices. The primary session inherits the user's client settings; Shipyard does not silently change a running primary session. The Codex launcher reads its adjacent standalone config and passes role registrations as CLI overrides; it preserves the user's global config and does not require a pre-existing named profile. `~/.codex/chief-of-staff --print-command` previews the arguments. Skill-only sessions can invoke `$shipyard` in Codex or `/shipyard` in Claude Code; delegation requires installed/native roles. None of these configurations starts a background runner.

When upgrading from fixed-role assets, preview and apply the native installer again with its default `--tier inherit` to remove old pins, then start a new session. Updating the skill package alone does not rewrite already installed role files.

Both clients now use the same hyphenated agent names and filenames. Legacy underscore role keys remain readable in saved settings and custom policies. During an explicit Codex setup upgrade, regular legacy agent files identified as Shipyard-owned are moved to adjacent backups after the new assets install; unowned or linked legacy files are retained and reported. Global configuration and session/authentication data are never purged.

If the host cannot pass task-level overrides, preview an explicit next-session preset and then add `--apply` when wanted:

```bash
python3 ~/.agents/skills/shipyard/scripts/install_clients.py --client both --tier balanced
```

`--tier economy`, `balanced`, or `deep` pins the selected pair in the installed native files. Those pins intentionally constrain per-task selection (especially on Codex); start a new primary session after applying. Reinstall with `--tier inherit --apply` to remove them and restore task-level override capability. Use `--policy /path/to/models.json` with an explicit tier to render a customized policy; see [models.md](models.md) for automatic selection and manual task overrides. Existing sessions/agents do not become dynamically reconfigured merely because files change.

| Responsibility | Codex role | Claude role |
| --- | --- | --- |
| Primary dispatcher | `chief-of-staff` / main | `chief-of-staff` / main |
| Workstream coordinator | `project-manager` | `project-manager` |
| Implementation | `implementation-worker` | `implementation-worker` |
| Architecture | `architecture-advisor` | `architecture-advisor` |
| Code review | `code-advisor` | `code-advisor` |
| Visual review | `visual-advisor` | `visual-advisor` |
| Independent verification | `verify-worker` | `verify-worker` |
| Scoped CI repair | `ci-worker` | `ci-worker` |
| Authorized delivery | `deliver-worker` | `deliver-worker` |

Use the actual configured role name. If delegation is unavailable, the primary agent handles work serially and records required independent evidence as unavailable; it does not claim a second review happened. Advisors remain read-only. Follow the host's permission model for every action; skill invocation does not expand authorization.
