# Layout and printing

## Preserve or adapt

Apply the paper choice from the initial question. By default, preserve each source page’s MediaBox, CropBox and rotation. Verify them page by page, including mixed-size documents. For annotation-only work, also preserve the original text and existing annotations. For scanned pages, use local OCR when available and compare the recognized text with the image. Align OCR coordinates to the displayed crop and rotation. Inspect low-confidence words, formulas and superscripts manually. Use a region note if text recognition is unreliable.

For subtitles, measure the actual ink bounds of adjacent lines including descenders, underlines and superscripts. Reserve space between a source and its translation and a larger gap before the next source. Treat each pair as one pagination unit. Choose a subtitle size relative to the source text and inspect it at actual size. Avoid shrinking dense subtitles to a few points.

If fixed geometry leaves no readable gap, use unobtrusive notes or a companion page when compatible with the request. If literal inline subtitles and unchanged geometry are both required and incompatible, explain the tradeoff. When reflow is allowed, use additional pages of the selected size, retain source styles and horizontal alignment, and paginate at pair boundaries. Keep the original paper dimensions unless the user requests a change. Preserve titles, figures and captions together.

For an explicit size change, use the requested standard or custom dimensions. Convert millimeters to PDF points with mm × 72 / 25.4 and inches with in × 72. Preserve orientation unless the user requests a change. Check every page against its target within 0.5 pt. Reserve printer-safe margins and inspect actual text and image extents.

## Physical printing

Prepare a print-ready file when requested. Send a physical job only on an explicit print request. Resolve the intended printer and file, inspect supported media, color, duplex and quality, and use requested settings. Keep printer media selection separate from PDF dimensions. If matching paper is unavailable, ask which available stock and scaling to use before submitting. Apply print-only scaling at the printer without rewriting the PDF. With CUPS, inspect with `lpstat -t` and `lpoptions -p PRINTER -l`. Use supported options with `lp` and retain the job ID.

Keep the editable PDF. If the print path drops annotations, flatten a disposable copy and compare rendered pages with the editable version, especially wavy lines and transparent highlights. Preserve vector text where possible. Check the queue after submission. Distinguish submitted, printing and completed states. If submission is uncertain, look for the job before retrying to avoid duplicate prints.
