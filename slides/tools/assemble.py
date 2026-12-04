#!/usr/bin/env python3
"""Assemble one 3-hour Vanderbilt deck per session from its manifest.

    python slides/tools/assemble.py --session 4            # one session
    python slides/tools/assemble.py --all
    python slides/tools/assemble.py --session 4 --stamp     # tag 'review' pages in red

Output: slides/out/decks/session-NN-YYYY-MM-DD.pdf

Order comes from slides/manifests/session-NN.yaml: generated VU frame slides
(title, agenda, logistics, quiz, dividers, break, synthesis, next week)
around the two adapted lecture decks, with Penn-specific pages dropped or
swapped. Frame PDFs are (re)generated automatically when missing; .pptx
sources are converted to PDF with LibreOffice.
"""
import argparse
import io
import json
import subprocess
import sys

import yaml
from pypdf import PdfReader, PdfWriter

import vu_slides as V

SLIDES = V.REPO / "slides"
SRC = SLIDES / "source"


def as_pdf(path):
    if path.suffix.lower() == ".pdf":
        return path
    pdf = path.with_suffix(".pdf")
    if not pdf.exists() or pdf.stat().st_mtime < path.stat().st_mtime:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(path.parent), str(path)],
                       check=True, capture_output=True)
    return pdf


def ensure_frames(man):
    pdf = SLIDES / man["frames"]
    roles = pdf.parent / (pdf.stem + ".roles.json")
    stale = pdf.exists() and pdf.stat().st_mtime < (V.REPO / "course.yaml").stat().st_mtime
    if not pdf.exists() or stale:
        subprocess.run([sys.executable, str(SLIDES / "tools" / "session_slides.py"),
                        "--session", str(man["session"]), "--pdf"], check=True)
    return PdfReader(str(pdf)), json.loads(roles.read_text())


def stamp(page, text):
    from reportlab.lib.colors import Color
    from reportlab.pdfgen import canvas
    w, h = float(page.mediabox.width), float(page.mediabox.height)
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(w, h))
    c.setFillColor(Color(0.85, 0.1, 0.1, alpha=0.9))
    c.rect(0, h - 22, min(w, 14 + 5.6 * len(text)), 22, stroke=0, fill=1)
    c.setFillColor(Color(1, 1, 1))
    c.setFont("Helvetica-Bold", 10)
    c.drawString(7, h - 15, text)
    c.save()
    buf.seek(0)
    page.merge_page(PdfReader(buf).pages[0])


def load_page(ref):
    """'vu/file.pdf#3' -> page object."""
    path, _, num = ref.partition("#")
    return PdfReader(str(as_pdf(SRC / path))).pages[int(num or 1) - 1]


def build(n, do_stamp=False):
    mpath = SLIDES / "manifests" / f"session-{n:02d}.yaml"
    if not mpath.exists():
        sys.exit(f"No manifest {mpath}. Run audit.py first.")
    man = yaml.safe_load(mpath.read_text())
    frames, roles = ensure_frames(man)
    out = PdfWriter()
    log = []
    for step in man["sequence"]:
        if "frames" in step:
            for role in step["frames"]:
                if role in roles:
                    out.add_page(frames.pages[roles[role] - 1])
        elif "deck" in step:
            src = SRC / step["deck"]
            if not src.exists():
                log.append(f"MISSING {step['deck']} — skipped (put the file in slides/source/)")
                continue
            reader = PdfReader(str(as_pdf(src)))
            drop = set(step.get("drop") or [])
            review = set(step.get("review") or [])
            replace = {int(k): v for k, v in (step.get("replace") or {}).items()}
            for i, page in enumerate(reader.pages, start=1):
                if i in replace:
                    out.add_page(load_page(replace[i]))
                elif i in drop:
                    continue
                else:
                    added = out.add_page(page)
                    if do_stamp and i in review:
                        stamp(added, f"REVIEW {src.name} p{i}: Penn-specific?")
            log.append(f"{step['deck']}: {len(reader.pages)} pages, dropped {len(drop)}, "
                       f"replaced {len(replace)}, review {len(review)}")
        elif "note" in step:
            log.append("NOTE " + step["note"])
    dest = SLIDES / "out" / "decks"
    dest.mkdir(parents=True, exist_ok=True)
    path = dest / f"session-{n:02d}-{man['date']}.pdf"
    with open(path, "wb") as f:
        out.write(f)
    print(f"Session {n}: {len(out.pages)} pages -> {path}")
    for line in log:
        print("   ", line)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--stamp", action="store_true", help="red tag on pages listed under review")
    a = ap.parse_args()
    nums = [n for n, _ in V.class_sessions()] if a.all else [a.session]
    if nums == [None]:
        ap.error("give --session N or --all")
    for n in nums:
        build(n, a.stamp)


if __name__ == "__main__":
    main()
