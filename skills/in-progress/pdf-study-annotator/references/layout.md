# Layout and printing

## Preserve or adapt

Apply the paper choice from the initial question. By default, preserve each source page’s MediaBox, CropBox and rotation. Verify them page by page, including mixed-size documents. For annotation-only work, also preserve the original text and existing annotations. For scanned pages, use local OCR when available and compare the recognized text with the image. Align OCR coordinates to the displayed crop and rotation. Inspect low-confidence words, formulas and superscripts manually. Use a region note if text recognition is unreliable.

For subtitles, measure the actual ink bounds of adjacent lines including descenders, underlines and superscripts. Reserve space between a source and its translation and a larger gap before the next source. Treat each pair as one pagination unit. Choose a subtitle size relative to the source text and inspect it at actual size. Avoid shrinking dense subtitles to a few points.

If fixed geometry leaves no readable gap, use unobtrusive notes or a companion page when compatible with the request. If literal inline subtitles and unchanged geometry are both required and incompatible, explain the tradeoff. When reflow is allowed, use additional pages of the selected size, retain source styles and horizontal alignment, and paginate at pair boundaries. Keep the original paper dimensions unless the user requests a change. Preserve titles, figures and captions together.

For an explicit size change, use the requested standard or custom dimensions. Convert millimeters to PDF points with mm × 72 / 25.4 and inches with in × 72. Preserve orientation unless the user requests a change. Check every page against its target within 0.5 pt. Reserve printer-safe margins and inspect actual text and image extents.

## Align inline translations

Use the original page as the coordinate reference. After an approved resize or reflow, use the corresponding source text in its final position. Keep both languages in the same local coordinate system. Apply crop, rotation and scaling transforms consistently.

Measure the visible source span, ignoring leading and trailing whitespace. Shape the translation with its final font and size before measuring its width W. Given source edges L and R, position each translated line as follows.

| Source | Translation start |
| --- | --- |
| Left-aligned or justified text | L, including any first-line indent |
| Centered heading | (L + R - W) / 2 |
| Right-aligned text | R - W |
| Bullet, numbered item or hanging indent | Start of the item text after the marker |
| Table cell, caption or side column | Apply the same alignment inside that local region |

If the renderer adds padding, compensate for it. Keep wrapped continuations within the same text region. Match the corresponding continuation indent when it differs from the first line. If the translation exceeds the available width, wrap at a meaningful boundary and reserve vertical space. Avoid sliding it into a neighboring cell or stretching it to fill the source width.

Reopen the draft and compare each pair's visible left edge, center or right edge. Aim for a difference within 1 PDF point. For selectable horizontal text, use [the alignment check](helper.md#check-translation-alignment). Apply reported offsets to the layout, regenerate the draft and verify again. Inspect complex scripts, OCR, rotated text, and lines with multiple source segments visually. Confirm each translation sits below the right source and above the next source in the same region.

## Physical printing

Prepare a print-ready file when requested. Send a physical job only on an explicit print request. Resolve the intended printer and file, inspect supported media, color, duplex and quality, and use requested settings. Keep printer media selection separate from PDF dimensions. If matching paper is unavailable, ask which available stock and scaling to use before submitting. Apply print-only scaling at the printer without rewriting the PDF. With CUPS, inspect with `lpstat -t` and `lpoptions -p PRINTER -l`. Use supported options with `lp` and retain the job ID.

Keep the editable PDF. If the print path drops annotations, flatten a disposable copy and compare rendered pages with the editable version, especially wavy lines and transparent highlights. Preserve vector text where possible. Check the queue after submission. Distinguish submitted, printing and completed states. If submission is uncertain, look for the job before retrying to avoid duplicate prints.
