"""Index selectable PDF lines and apply reviewed highlights or squiggly underlines."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

MIN_PYTHON = (3, 9)
MIN_PYMUPDF = (1, 24, 3)


def load_pdf():
    if sys.version_info < MIN_PYTHON:
        raise SystemExit("Python 3.9 or newer is required. See references/helper.md.")
    minimum = ".".join(map(str, MIN_PYMUPDF))
    hint = (f'Activate a virtual environment and run python -m pip install --upgrade "PyMuPDF>={minimum}". '
            f"Current interpreter: {sys.executable}. See references/helper.md.")
    try:
        import pymupdf
    except (ImportError, OSError) as error:
        raise SystemExit(f"Cannot load PyMuPDF ({error}). {hint}") from None
    version = getattr(pymupdf, "VersionBind", "")
    match = re.match(r"^(\d+)\.(\d+)\.(\d+)", version)
    if not match or tuple(map(int, match.groups())) < MIN_PYMUPDF:
        raise SystemExit(f"Unsupported PyMuPDF version: {version or 'unknown'}. {hint}")
    return pymupdf


def extract(page):
    lines = []
    for block in page.get_text("rawdict", flags=pdf.TEXTFLAGS_RAWDICT & ~pdf.TEXT_PRESERVE_IMAGES)["blocks"]:
        for line in block.get("lines", []):
            chars = [(char, span["color"]) for span in line["spans"] for char in span["chars"]]
            text = "".join(char["c"] for char, _ in chars)
            if text.strip():
                lines.append((text, line, chars))
    return lines


def index(doc, digest):
    for page in doc:
        rows = []
        for number, (text, line, chars) in enumerate(extract(page), 1):
            rows.append(dict(line=number, text=text, box=line["bbox"], direction=line["dir"],
                             colors=sorted({f"#{c:06x}" for _, c in chars})))
        print(json.dumps(dict(sha256=digest, page=page.number + 1, size=list(page.rect)[2:],
                              rotation=page.rotation, lines=rows), ensure_ascii=False))


def locate(span, rows):
    number, target = span["line"], span["text"]
    if not 1 <= number <= len(rows) or not target.strip():
        raise ValueError(f"Invalid span: {span}")
    text, line, chars = rows[number - 1]
    if tuple(line["dir"]) != (1, 0) or len(text) != len(chars):
        raise ValueError(f"Use manual quads for line {number}")
    hits = [m.start() for m in re.finditer(re.escape(target), text)]
    occurrence = span.get("occurrence", 1)
    if not 1 <= occurrence <= len(hits) or (len(hits) > 1 and "occurrence" not in span):
        raise ValueError(f"Missing or ambiguous text on line {number}: {target!r}")
    start = hits[occurrence - 1]
    selected = chars[start:start + len(target)]
    box = pdf.Rect(selected[0][0]["bbox"])
    for char, _ in selected:
        box |= pdf.Rect(char["bbox"])
    return box.quad, {color for _, color in selected}


def check_alignment(doc, plan, digest):
    """Check final span positions and report horizontal corrections in points."""
    if plan["sha256"] != digest or not plan["pairs"]:
        raise ValueError("Use a nonempty alignment plan for the indexed PDF")
    anchors = {"left": lambda r: r.x0, "center": lambda r: (r.x0 + r.x1) / 2,
               "right": lambda r: r.x1}
    problems = []
    page_number = None
    for pair in plan["pairs"]:
        number = pair["page"]
        if not 1 <= number <= len(doc):
            raise ValueError(f"Invalid page: {number}")
        if number != page_number:
            rows = extract(doc[number - 1])
            page_number = number
        anchor = anchors[pair.get("align", "left")]
        source = locate(pair["source"], rows)[0].rect
        target = locate(pair["translation"], rows)[0].rect
        shift = anchor(source) - anchor(target)
        issues = []
        if abs(shift) > 1:
            issues.append("horizontal offset")
        if target.y0 < source.y1 - 1:
            issues.append("check overlap or vertical order")
        if "next" in pair and target.y1 > locate(pair["next"], rows)[0].rect.y0 + 1:
            issues.append("check next line")
        if "bounds" in pair:
            left, right = pair["bounds"]
            if target.x0 < left - 1 or target.x1 > right + 1:
                issues.append("outside text region")
        if issues:
            problems.append(dict(page=number, source=pair["source"]["line"],
                                 translation=pair["translation"]["line"],
                                 shift_x=round(shift, 3), issues=issues))
    print(json.dumps(dict(pairs=len(plan["pairs"]), problems=problems)))
    if problems:
        raise SystemExit(1)


def apply(doc, plan, digest, output):
    if plan["sha256"] != digest or not plan["marks"]:
        raise ValueError("Use a nonempty plan for the indexed PDF")
    expected = {}
    occupied = set()
    for item in plan["marks"]:
        number = item["page"]
        kind, color, note = item["kind"], item["color"], item["note"]
        if not 1 <= number <= len(doc) or kind not in ("highlight", "pattern"):
            raise ValueError(f"Invalid page or kind: {number}, {kind}")
        if not re.fullmatch("#[0-9a-fA-F]{6}", color) or not note.strip():
            raise ValueError("Supply a #RRGGBB color and a note")
        rgb = tuple(b / 255 for b in bytes.fromhex(color[1:]))
        page = doc[number - 1]
        if number not in expected:
            expected[number] = (extract(page), len(list(page.annots())), [])
        rows, _, added = expected[number]
        if not item["groups"]:
            raise ValueError("Each mark needs at least one group")
        for group in item["groups"]:
            if not group:
                raise ValueError("Empty span group")
            quads = []
            for span in group:
                quad, ink = locate(span, rows)
                key = (number, kind, tuple(quad.rect))
                if key in occupied or quad.rect.is_empty:
                    raise ValueError(f"Duplicate or empty mark: {span}")
                if kind == "pattern" and int(color[1:], 16) in ink:
                    raise ValueError("Choose a pattern color different from the text")
                occupied.add(key)
                quads.append(quad)
            if kind == "highlight":
                ann = page.add_highlight_annot(quads)
                ann.set_opacity(0.4)
            else:
                ann = page.add_squiggly_annot(quads)
            ann.set_colors(stroke=rgb)
            ann.set_info(content=note)
            ann.set_flags(ann.flags | pdf.PDF_ANNOT_IS_PRINT)
            ann.update()
            added.append((ann.type[1], note, rgb, len(quads)))

    payload = doc.tobytes(deflate=True)
    with pdf.open(stream=payload, filetype="pdf") as check:
        if len(doc) != len(check):
            raise ValueError("Page count changed")
        for before, after in zip(doc, check):
            if before.rect != after.rect or before.get_text() != after.get_text():
                raise ValueError(f"Layout or text changed on page {after.number + 1}")
        for number, (_, old, added) in expected.items():
            page = check[number - 1]
            annotations = list(page.annots())
            if len(annotations) != old + len(added):
                raise ValueError(f"Unexpected annotation count on page {number}")
            for ann, (kind, note, rgb, count) in zip(annotations[old:], added):
                if (ann.type[1] != kind or ann.info["content"] != note
                        or len(ann.vertices) != 4 * count
                        or not ann.flags & pdf.PDF_ANNOT_IS_PRINT
                        or any(abs(x - y) > 0.001 for x, y in zip(ann.colors["stroke"], rgb))
                        or not page.rect.contains(ann.rect * page.rotation_matrix)):
                    raise ValueError(f"Check annotation on page {number}: {note}")
    with output.open("xb") as stream:
        stream.write(payload)
    print(json.dumps(dict(pages=len(doc), marks=len(plan["marks"]),
                          annotations=sum(len(v[2]) for v in expected.values()))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("--check-deps", action="store_true",
                        help="Check Python and PyMuPDF without reading a PDF")
    parser.add_argument("--check-alignment", type=Path, metavar="PAIRS",
                        help="Check source and translation positions in a draft PDF")
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    global pdf
    if args.check_deps:
        if args.source or args.plan or args.output or args.check_alignment:
            parser.error("Use --check-deps on its own")
        pdf = load_pdf()
        print(f"Python {sys.version.split()[0]}, PyMuPDF {pdf.VersionBind} ({sys.executable})")
        return
    if not args.source:
        parser.error("Provide a source PDF or use --check-deps")
    if args.check_alignment and (args.plan or args.output):
        parser.error("Run --check-alignment separately from annotation")
    if bool(args.plan) != bool(args.output):
        parser.error("Supply --plan and --output together")
    pdf = load_pdf()
    source = args.source.read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    with pdf.open(stream=source, filetype="pdf") as doc:
        if doc.needs_pass or not doc.permissions & pdf.PDF_PERM_ANNOTATE:
            parser.error("An accessible PDF with annotation permission is required")
        if args.check_alignment:
            check_alignment(doc, json.loads(args.check_alignment.read_text(encoding="utf-8")), digest)
        elif args.plan:
            apply(doc, json.loads(args.plan.read_text(encoding="utf-8")), digest, args.output)
        else:
            index(doc, digest)


if __name__ == "__main__":
    main()
