---
name: pdf-study-annotator
description: Annotate PDFs for study across subjects and languages. Use when a reader wants key concepts highlighted, bilingual subtitles, vocabulary pairs, reusable writing patterns, proofread study copies, or print-ready versions of annotated material.
---

# PDF Study Annotator

Produce a separate study copy. Preserve the source, its reading order, and existing editorial emphasis. Work locally when possible. Keep private pages, extracted text and annotation plans out of shared repositories.

## Ask about paper size first

At the start of each job, ask once for the whole batch unless the user has already specified the paper choice for this job. Use the user's language.

> Would you like to keep each original PDF page size and orientation (default), or change the paper size? If changing it, which size should I use?

Offer the original as the first and default option. Preserve each page individually, including mixed sizes and orientations, if the user chooses the default or gives no preference. If the user requests a change without a target, ask for the target before resizing. Continue read-only inspection while waiting. Only resize on explicit instruction. A request to annotate, translate, or print does not imply permission to change the PDF page size.

## Choose the learning task

Use the user's latest instructions and carry forward compatible choices from earlier revisions. Apply only the requested modes. For an open-ended request to annotate a PDF for study, start with key concepts in the original language.

- **Concepts.** Identify the learning goal of each section. Highlight the smallest useful term or claim. Attach a concise definition, distinction, or retrieval question grounded in that passage. In a statistics chapter, for example, distinguish a parameter from its estimator. In a history chapter, link a cause to its consequence. Keep units, negation, and qualifying conditions intact.
- **Language study.** Read [Language study](references/language.md) for bilingual text, proofreading, vocabulary, and writing patterns. Select the source and target languages from the request. For inline translations, place each translation directly beneath its source at the same horizontal anchor. Follow the source indentation, alignment and column. Verify the pairs using [Layout and printing](references/layout.md).
- **Layout and printing.** Read [Layout and printing](references/layout.md) before inserting text, changing paper size, handling scans or sending a job to a printer.

## Build and check the copy

1. Resolve the exact input set. For revisions, distinguish original PDFs from earlier generated versions. Inventory page sizes, orientation, text coverage, annotations, tables, diagrams, and repeated headers. Check a dense page and a structurally unusual one before scaling up.
2. Extract text with geometry. Determine reading order visually when columns, sidebars or slides disagree with extraction order. Track source file, page, line or region, and occurrence. Keep these anchors through translation and correction.
3. Complete requested corrections and page layout before marking. Regenerate anchors after any text or geometry change. Reapply only annotations that still match. When revising a layer, retain unrelated marks and avoid stacking duplicates.
4. Make a semantic pass through every requested section. For each selection, record its learning purpose, visible words, paired spans if relevant, and a short note. Skip uncertain matches. Assign colors locally so nearby pairs remain distinguishable. Use different mark shapes for different learning tasks.
5. For selectable horizontal text, use [the annotation helper](references/helper.md) to inspect pages, apply a reviewed plan and check the output. Before first use, run `python3 scripts/annotate.py --check-deps` from the skill directory. Follow the helper guide if the check fails. The agent makes the teaching decisions. The helper places marks. Use native PDF quads for rotated text or region-based notes on diagrams.
6. Reopen every output. Verify page count and dimensions against the requested layout, text coverage against the final draft, and paired locations, notes and colors against the plan. Render representative pages with annotations enabled. Inspect clipped marks, dense lines, column transitions, symbols, and page boundaries. Fix failures before packaging.
7. Deliver the annotated PDFs. For batches, retain recognizable filenames and offer a ZIP. Include a change log if wording changed. Report what was checked, counts by logical group rather than individual rectangles, and any OCR, translation or review limits. Keep original files and intermediate working data out of the delivery unless requested.
