"""Index selectable PDF lines and apply reviewed highlights or squiggly underlines."""

import argparse
import hashlib
import json
import re
from pathlib import Path

import pymupdf as pdf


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
    parser.add_argument("source", type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if bool(args.plan) != bool(args.output):
        parser.error("Supply --plan and --output together")
    source = args.source.read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    with pdf.open(stream=source, filetype="pdf") as doc:
        if doc.needs_pass or not doc.permissions & pdf.PDF_PERM_ANNOTATE:
            parser.error("An accessible PDF with annotation permission is required")
        if args.plan:
            apply(doc, json.loads(args.plan.read_text(encoding="utf-8")), digest, args.output)
        else:
            index(doc, digest)


if __name__ == "__main__":
    main()
