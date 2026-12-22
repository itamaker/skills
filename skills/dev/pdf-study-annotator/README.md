# PDF Study Annotator

Turn a PDF into a study copy you can review on screen or print. Highlight concepts, pair vocabulary with translations, or mark the parts of a sentence you can reuse in your own writing. The original file stays intact.

## Install

Pick one route to avoid duplicate skills.

**Codex and other agents using skills.sh** — install just this skill.

```bash
npx skills@latest add itamaker/skills --skill=pdf-study-annotator
```

**Claude Code** — install the plugin, which includes this skill.

```text
/plugin marketplace add itamaker/skills
/plugin install itamaker-skills@itamaker
```

## Try it

Attach a PDF or give the agent its path. Name the subject, the learning goal and any layout constraints. Choose only the features you need.

### Study a textbook

> Use $pdf-study-annotator on statistics.pdf. Highlight the key concepts in each section and add a short self-test question to each highlight. Preserve the equations and diagrams.

### Learn a language

> Use $pdf-study-annotator on essay.pdf. Add Simplified Chinese translations beneath the corresponding English lines. Match the original indentation and center the translated headings. Highlight each vocabulary pair in the same color. Use colored wavy underlines for reusable writing patterns.

For example, in the sentence below, bold shows where the wave goes. The two marked fragments share a color. The content between them remains available as a slot for your own example.

> Libraries **not only** lend books **but also** provide workspaces.

The annotation note explains the structure: **not only A but also B**, with parallel verb phrases. Sentences without a useful pattern can remain unmarked.

### Proofread and prepare a batch

> Review the essays in this folder for grammar and spelling. Preserve the author's meaning. Show the original and corrected sentences in a change log. Prepare separate A4 study copies and keep each translation on the same page as its source.

## Paper and printing

The agent asks once per batch about paper size unless you already specified it. **The default preserves each page's original dimensions and orientation**, including mixed-size documents. If an inline translation would overlap nearby text, the agent checks the available space and explains any layout tradeoff. Request a new paper size or reflow when needed.

A print-ready copy is a file. The agent sends a physical print job only when you explicitly request one.

## Local helper

The agent selects concepts, translates, proofreads and plans the layout. The bundled Python helper indexes selectable text, checks translation positions, and applies reviewed highlights and wavy underlines. It requires Python 3.9+ and PyMuPDF 1.24.3+.

From this skill directory, check the environment without opening a document or installing anything.

```sh
python3 scripts/annotate.py --check-deps
```

See the [helper guide](references/helper.md) for installation on macOS, Linux and Windows, a sample annotation plan, and alignment checks. Scanned pages may require OCR. Review complex layouts and language choices visually before relying on the output.

## Further reading

- [Language study](references/language.md) covers corrections, translation pairs and writing patterns.
- [Layout and printing](references/layout.md) covers position, spacing, paper size and printer settings.
- [Skill instructions](SKILL.md) describe the complete agent workflow.
