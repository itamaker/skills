"""Keep the playbook and principles layer wired into entry and contracts."""

from pathlib import Path
import re
import unittest


SKILL = Path(__file__).resolve().parents[2]
REFERENCES = SKILL / 'references'
PLAYBOOKS = REFERENCES / 'playbooks'
EXPECTED = ('bug-fix', 'perf', 'feature', 'refactoring', 'investigation',
            'session-handoff', 'bakeoff', 'eval', 'formal-verification',
            'hillclimb', 'runtime-forensics', 'trace-forensics',
            'visual-parity', 'pr-shepherd', 'land-stack', 'multi-phase',
            'autopilot')


def links(text):
    return re.findall(r'\]\(([^)#]+)(?:#[^)]*)?\)', text)


class PlaybooksPrinciplesTests(unittest.TestCase):
    def test_every_playbook_is_indexed_and_shaped(self):
        index = (PLAYBOOKS / 'README.md').read_text()
        for name in EXPECTED:
            with self.subTest(playbook=name):
                self.assertIn(f'({name}.md)', index)
                text = (PLAYBOOKS / f'{name}.md').read_text()
                self.assertIn('Principles usually triggered:', text)
                self.assertIn('## Reply', text)
                self.assertRegex(text, r'(?m)^1\. ')

    def test_entry_and_contracts_reference_the_layer(self):
        skill = (SKILL / 'SKILL.md').read_text()
        self.assertIn('(references/playbooks/README.md)', skill)
        self.assertIn('(references/principles.md)', skill)
        brief = (REFERENCES / 'roles/README.md').read_text()
        self.assertIn('Playbook:', brief)
        worker = (REFERENCES / 'roles/implementation-worker.md').read_text()
        self.assertIn('Principles:', worker)
        self.assertIn('(../principles.md)', worker)
        advisor = (REFERENCES / 'roles/code-advisor.md').read_text()
        self.assertIn('(../principles.md)', advisor)
        self.assertIn('(../code.md)', advisor)
        self.assertIn('(../code.md)', worker)
        self.assertIn('(references/code.md)', skill)

    def test_principles_state_they_add_no_gates(self):
        text = (REFERENCES / 'principles.md').read_text()
        self.assertIn('never adds a check', text)
        self.assertGreaterEqual(text.count('Trigger:'), 8)

    def test_panel_ceiling_and_patch_id_are_wired(self):
        coordination = (REFERENCES / 'coordination.md').read_text()
        self.assertIn('### Review panel', coordination)
        self.assertIn('coverage gap', coordination)
        brief = (REFERENCES / 'roles/README.md').read_text()
        self.assertIn('are the whole bar', brief)
        verification = (REFERENCES / 'verification.md').read_text()
        self.assertIn('git patch-id', verification)
        skill = (SKILL / 'SKILL.md').read_text()
        self.assertIn('review panel', skill)

    def test_code_standards_are_numbered_and_subordinate(self):
        text = (REFERENCES / 'code.md').read_text()
        rules = re.findall(r'\*\*C(\d+)\.', text)
        self.assertEqual([int(n) for n in rules],
                         list(range(1, len(rules) + 1)))
        self.assertGreaterEqual(len(rules), 12)
        self.assertIn("project's own", text)

    def test_relative_links_resolve(self):
        files = [SKILL / 'SKILL.md', REFERENCES / 'principles.md',
                 REFERENCES / 'code.md', REFERENCES / 'writing.md',
                 REFERENCES / 'routing.md', REFERENCES / 'communication.md',
                 REFERENCES / 'code-languages.md', REFERENCES / 'guide.md',
                 REFERENCES / 'automation.md', PLAYBOOKS / 'README.md']
        files += [PLAYBOOKS / f'{name}.md' for name in EXPECTED]
        for path in files:
            for target in links(path.read_text()):
                if '://' in target:
                    continue
                with self.subTest(file=path.name, target=target):
                    self.assertTrue((path.parent / target).resolve().exists(),
                                    f'{path} -> {target}')


if __name__ == '__main__':
    unittest.main()
