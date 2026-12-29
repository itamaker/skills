"""Generate the Claude and Codex role assets from one canonical source.

`assets/role-assets.json` is the only hand-edited copy of each role's
description and instructions. The per-client files under `assets/claude/`
and `assets/codex/` are generated; editing them directly creates drift
that `--check` (and the test suite) rejects.

Usage:
    python3 generate_role_assets.py           # rewrite generated files
    python3 generate_role_assets.py --check   # fail if any file drifted
"""

import json
from pathlib import Path
import sys

SKILL = Path(__file__).resolve().parents[1]
SOURCE = SKILL / 'assets/role-assets.json'
ROOTS = {'claude': '~/.claude/skills/shipyard',
         'codex': '~/.agents/skills/shipyard'}


def render_claude(role, entry):
    lines = ['---', f'name: {role}', f"description: {entry['description']}"]
    if entry.get('claude_tools'):
        lines.append(f"tools: {entry['claude_tools']}")
    lines += ['---', '', entry['body'].replace('{root}', ROOTS['claude']), '']
    return '\n'.join(lines)


def render_codex(role, entry):
    body = entry['body'].replace('{root}', ROOTS['codex'])
    return (f'name = "{role}"\n'
            f'description = "{entry["description"]}"\n'
            f'developer_instructions = """\n{body}\n"""\n')


def generated():
    roles = json.loads(SOURCE.read_text())
    files = {}
    for role, entry in roles.items():
        files[SKILL / f'assets/claude/agents/{role}.md'] = render_claude(role, entry)
        files[SKILL / f'assets/codex/agents/{role}.toml'] = render_codex(role, entry)
    return files


def main(argv):
    check = '--check' in argv
    drifted = []
    for path, content in generated().items():
        current = path.read_text() if path.exists() else None
        if current == content:
            continue
        drifted.append(path.relative_to(SKILL).as_posix())
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
    if check and drifted:
        print('Role assets drifted from assets/role-assets.json:')
        for name in drifted:
            print(f'  {name}')
        print('Run scripts/generate_role_assets.py and commit the result.')
        return 1
    print('Role assets up to date.' if not drifted
          else f'Regenerated {len(drifted)} role asset file(s).')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
