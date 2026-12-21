# Apply a reviewed plan

Use Python 3.9+ and PyMuPDF 1.24.3+ in the active environment. If missing, install with `python3 -m pip install "PyMuPDF>=1.24.3"` in a virtual environment. Run from the skill directory or resolve the script relative to this skill.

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
