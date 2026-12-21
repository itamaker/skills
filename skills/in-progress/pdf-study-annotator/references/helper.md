# Apply a reviewed plan

## Check the environment

The local annotation helper requires Python 3.9+ and one direct third-party package, PyMuPDF 1.24.3+. The remaining imports use the standard library. Reading the study instructions requires no Python packages. OCR and translation tools depend on the workflow you choose.

From the skill directory, run:

```sh
python3 scripts/annotate.py --check-deps
```

Success prints both versions and the interpreter path. A failed check exits with a nonzero status and setup guidance. Normal indexing and annotation run the same checks. The check never reads a PDF or installs packages.

## Install only when needed

If Python is missing or too old, install a supported Python 3 release first. If PyMuPDF is missing, outdated or fails to load, use an isolated environment outside the skill folder. On macOS or Linux:

```sh
python3 -m venv "$HOME/.venvs/pdf-study-annotator"
. "$HOME/.venvs/pdf-study-annotator/bin/activate"
python3 -m pip install --upgrade "PyMuPDF>=1.24.3"
python3 scripts/annotate.py --check-deps
```

On Windows PowerShell:

```powershell
py -3 -m venv "$HOME\.venvs\pdf-study-annotator"
$python = "$HOME\.venvs\pdf-study-annotator\Scripts\python.exe"
& $python -m pip install --upgrade "PyMuPDF>=1.24.3"
& $python scripts/annotate.py --check-deps
```

Run subsequent commands with the same interpreter. In PowerShell replace `python3` with `& $python`. In a new shell, reactivate the environment or use its interpreter path directly.

## Index and annotate

```sh
python3 scripts/annotate.py draft.pdf > lines.jsonl
python3 scripts/annotate.py draft.pdf --plan marks.json --output study.pdf
```

The index contains one JSON object per page. Page and line numbers start at 1. Boxes are in unrotated PDF page coordinates as returned by PyMuPDF. Empty pages may require OCR. Inspect line order against a rendering. Copy the SHA-256 digest into the plan to catch stale coordinates.

Example for a line reading "Libraries not only lend books but also provide workspaces." followed by "A confidence interval estimates a range of plausible values."

```json
{
  "sha256": "REPLACE_WITH_INDEX_DIGEST",
  "marks": [
    {
      "page": 1,
      "kind": "pattern",
      "color": "#8638B4",
      "note": "Addition. Not only A but also B. Use parallel verb phrases.",
      "groups": [[
        {"line": 1, "text": "not only"},
        {"line": 1, "text": "but also"}
      ]]
    },
    {
      "page": 1,
      "kind": "highlight",
      "color": "#FFCA42",
      "note": "How does sample size affect the width of this interval?",
      "groups": [[{"line": 2, "text": "confidence interval"}]]
    }
  ]
}
```

Each mark shares one page, color and note. Each inner group becomes one editable annotation. Put a translation in a second group to pair it with its source. Use separate spans for wrapped terms and discontinuous patterns. For a repeated literal on a line, specify `"occurrence": 2` for its second non-overlapping match. Spelling, whitespace and punctuation must match the index exactly. Check boundaries yourself, especially for short strings. For marks across pages, use separate entries with the same note and color.

Use fresh output paths. Rebuild from the same clean draft when revising a plan. The script retains existing annotations and rejects duplicate spans of the same kind within the plan. It checks text, page dimensions and new annotation metadata on reopening. Review visual placement and semantic accuracy separately. OCR, translation, proofreading, reflow, and physical printing are agent workflows outside this helper.
