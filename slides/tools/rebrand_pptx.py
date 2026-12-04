#!/usr/bin/env python3
"""Apply the text replacements in slides/rebrand.yaml to editable decks.

    python slides/tools/rebrand_pptx.py slides/source/penn/2-3-design-tools.pptx
    python slides/tools/rebrand_pptx.py slides/source/penn/*.pptx

Writes <name>-vu.pptx next to each input (originals untouched). Replacement
happens run-by-run so fonts, colors and sizes are preserved; a phrase split
across differently-formatted runs is replaced at the paragraph level instead
(keeping the first run's formatting). Speaker notes are rebranded too.

Use this when you have the Penn source as PowerPoint, or after exporting a
Keynote deck via File > Export To > PowerPoint. To edit a Keynote file in
place instead, use keynote_rebrand.js.
"""
import sys
import pathlib

import yaml
from pptx import Presentation

ROOT = pathlib.Path(__file__).resolve().parents[2]
REPL = yaml.safe_load((ROOT / "slides" / "rebrand.yaml").read_text())["replace"]


def fix_paragraph(p):
    n = 0
    for run in p.runs:
        new = run.text
        for a, b in REPL.items():
            new = new.replace(a, b)
        if new != run.text:
            run.text, n = new, n + 1
    full = "".join(r.text for r in p.runs)
    if p.runs and any(a in full for a in REPL):
        for a, b in REPL.items():
            full = full.replace(a, b)
        p.runs[0].text = full
        for r in p.runs[1:]:
            r.text = ""
        n += 1
    return n


def frames_of(shape):
    if shape.has_text_frame:
        yield shape.text_frame
    if shape.shape_type == 6:  # group
        for s in shape.shapes:
            yield from frames_of(s)
    if getattr(shape, "has_table", False) and shape.has_table:
        for row in shape.table.rows:
            for cell in row.cells:
                yield cell.text_frame


def rebrand(path):
    prs = Presentation(str(path))
    count = 0
    for slide in prs.slides:
        tfs = [tf for sh in slide.shapes for tf in frames_of(sh)]
        if slide.has_notes_slide:
            tfs.append(slide.notes_slide.notes_text_frame)
        for tf in tfs:
            for p in tf.paragraphs:
                count += fix_paragraph(p)
    out = path.with_name(path.stem + "-vu.pptx")
    prs.save(out)
    print(f"{path.name}: {count} replacements -> {out.name}")
    return out


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        p = pathlib.Path(arg)
        if p.suffix.lower() == ".pptx" and not p.stem.endswith("-vu"):
            rebrand(p)
