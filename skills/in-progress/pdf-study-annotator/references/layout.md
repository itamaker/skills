# Layout and printing

## Preserve or adapt

For annotation-only work, keep the page boxes, original text and existing annotations. For scanned pages, use local OCR when available and compare the recognized text with the image. Align OCR coordinates to the displayed crop and rotation. Inspect low-confidence words, formulas and superscripts manually. Use a region note if text recognition is unreliable.

For subtitles, measure the actual ink bounds of adjacent lines including descenders, underlines and superscripts. Reserve space between a source and its translation and a larger gap before the next source. Treat each pair as one pagination unit. Start around 9–10 pt for translated body text on A4 and inspect at actual size. Avoid shrinking dense subtitles to a few points.

If fixed geometry leaves no readable gap, use unobtrusive notes or a companion page when compatible with the request. If literal inline subtitles and unchanged geometry are both required and incompatible, explain the tradeoff. When reflow is allowed, add vertical space, retain source styles and horizontal alignment, and paginate at pair boundaries. Preserve titles, figures and captions together.

For A4, use 210 × 297 mm, swapping dimensions for landscape. Convert millimeters to PDF points with mm × 72 / 25.4. Inspect every final page within 0.5 pt tolerance. Reserve printer-safe margins. A tall page with A4 width alone will shrink at print time. Check actual text and image extents, not just the media box.

## Physical printing

Prepare a print-ready file when requested. Send a physical job only on an explicit print request. Resolve the intended printer and file, inspect supported media, color, duplex and quality, and use requested settings. With CUPS, inspect with `lpstat -t` and `lpoptions -p PRINTER -l`. Use supported options with `lp` and retain the job ID.

Keep the editable PDF. If the print path drops annotations, flatten a disposable copy and compare rendered pages with the editable version, especially wavy lines and transparent highlights. Preserve vector text where possible. Check the queue after submission. Distinguish submitted, printing and completed states. If submission is uncertain, look for the job before retrying to avoid duplicate prints.
