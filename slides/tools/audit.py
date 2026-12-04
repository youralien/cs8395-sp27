#!/usr/bin/env python3
"""Find Penn-specific slides and write per-session manifests.

    python slides/tools/audit.py

Reads every .pdf / .pptx in slides/source/penn/ (export Keynote decks to PDF
or PowerPoint first), checks each slide's text against the `flag:` patterns
in slides/rebrand.yaml, and writes:

  slides/out/audit.md            human-readable report, slide by slide
  slides/out/audit.csv           same data for a spreadsheet
  slides/manifests/session-NN.yaml   one per class meeting (only created if
                                     missing, so your edits are never overwritten)

Limitation: text inside images (e.g. a Penn logo PNG) can't be read. Page 1 of
every Penn deck is dropped by default because the generated Vanderbilt title
and topic-divider slides replace it.
"""
import csv
import re

import yaml

import vu_slides as V

SLIDES = V.REPO / "slides"
PENN = SLIDES / "source" / "penn"
RULES = yaml.safe_load((SLIDES / "rebrand.yaml").read_text())
FLAGS = [(f["kind"], re.compile(f["pattern"], re.I)) for f in RULES["flag"]]


def page_texts(path):
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return [(p.extract_text() or "") for p in PdfReader(str(path)).pages]
    if path.suffix.lower() == ".pptx":
        from pptx import Presentation
        out = []
        for slide in Presentation(str(path)).slides:
            chunks = [sh.text_frame.text for sh in slide.shapes if sh.has_text_frame]
            if slide.has_notes_slide:
                chunks.append(slide.notes_slide.notes_text_frame.text)
            out.append("\n".join(chunks))
        return out
    return []


def audit_deck(path):
    rows = []
    for i, text in enumerate(page_texts(path), start=1):
        hits = []
        for kind, rx in FLAGS:
            m = rx.search(text)
            if m:
                hits.append((kind, m.group(0)))
        first = text.strip().splitlines()[0][:70] if text.strip() else "(no text — image-only slide?)"
        rows.append({"deck": path.name, "page": i, "first_line": first,
                     "kinds": sorted({k for k, _ in hits}), "matches": [m for _, m in hits]})
    return rows


def find_source(name):
    """Match course.yaml penn_slides name to a file, allowing .pdf/.pptx and -vu variants."""
    if not name:
        return None
    stem = name.rsplit(".", 1)[0]
    for cand in [f"{stem}-vu.pdf", f"{stem}.pdf", f"{stem}-vu.pptx", f"{stem}.pptx"]:
        if (PENN / cand).exists():
            return PENN / cand
    return None


def penn_entry(name, audits):
    src = find_source(name)
    entry = {"deck": f"penn/{src.name}" if src else f"penn/{name}"}
    drop, review = [1], []
    for r in audits.get(src.name if src else "", []):
        if r["page"] == 1 or not r["kinds"]:
            continue
        actions = {RULES["default_action"].get(k, "review") for k in r["kinds"]}
        (drop if "drop" in actions else review).append(r["page"])
    entry.update({"drop": drop, "review": review, "replace": {}})
    if not src:
        entry["missing"] = True
    return entry


def manifest_for(n, s, audits):
    frames_name = f"session-{n:02d}-{s['date']:%Y-%m-%d}-frames"
    seq = [{"frames": ["title", "agenda", "logistics"] + (["quiz"] if s.get("quiz") else []) + ["topic_a"]}]
    for i, t in enumerate(s["topics"][:2]):
        if i == 1:
            seq.append({"frames": ["break", "topic_b"]})
        if t.get("vu_slides"):
            # page 1 is the lecture's own divider; the generated topic divider replaces it
            seq.append({"deck": f"vu/{t['vu_slides']}", "drop": [1], "review": [], "replace": {}})
            continue
        if not t.get("penn_slides"):
            seq.append({"note": f"No Penn deck for '{t['title']}'. Add your own: deck: vu/<file>.pdf"})
            continue
        names = t["penn_slides"] if isinstance(t["penn_slides"], list) else [t["penn_slides"]]
        for name in names:
            seq.append(penn_entry(name, audits))
    seq.append({"frames": ["synthesis", "next"] if len(s["topics"]) > 1 else ["next"]})
    return {"session": n, "date": str(s["date"]), "theme": s["theme"],
            "frames": f"out/frames/{frames_name}.pdf", "sequence": seq}


HEADER = """# Session {n} manifest — edit freely; audit.py will not overwrite this file.
# sequence is the order of the final deck. For each Penn deck:
#   drop:    pages to remove (page 1 = Penn title, replaced by VU divider)
#   review:  flagged pages kept for now; look at them, then move to drop/replace or delete from list
#   replace: {{page: "vu/file.pdf#N"}} swaps a Penn page for page N of your own slide PDF
# frames: roles from the generated VU slides (title, agenda, logistics, quiz, topic_a, break,
#         topic_b, synthesis, next)
"""


def export_rules_json():
    """keynote_rebrand.js can't read YAML, so mirror the rules as JSON."""
    import json
    (SLIDES / "rebrand.json").write_text(json.dumps(
        {"replace": RULES["replace"], "flag": RULES["flag"]}, indent=1, ensure_ascii=False))


def main():
    export_rules_json()
    PENN.mkdir(parents=True, exist_ok=True)
    decks = sorted(p for p in PENN.iterdir() if p.suffix.lower() in (".pdf", ".pptx"))
    audits = {p.name: audit_deck(p) for p in decks}

    out = SLIDES / "out"
    out.mkdir(exist_ok=True)
    with open(out / "audit.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["deck", "page", "flag_kinds", "matched_text", "first_line"])
        for rows in audits.values():
            for r in rows:
                if r["kinds"]:
                    w.writerow([r["deck"], r["page"], " ".join(r["kinds"]), " | ".join(r["matches"]), r["first_line"]])

    md = ["# Penn → Vanderbilt slide audit", "",
          f"{len(decks)} deck(s) scanned in `slides/source/penn/`.", ""]
    for name, rows in audits.items():
        flagged = [r for r in rows if r["kinds"]]
        md.append(f"## {name} — {len(rows)} slides, {len(flagged)} flagged")
        for r in flagged:
            md.append(f"- **p{r['page']}** [{', '.join(r['kinds'])}] “{r['first_line']}” — matched: "
                      + ", ".join(f"`{m}`" for m in r["matches"]))
        md.append("")
    (out / "audit.md").write_text("\n".join(md))

    mdir = SLIDES / "manifests"
    mdir.mkdir(exist_ok=True)
    created = 0
    for n, s in V.class_sessions():
        path = mdir / f"session-{n:02d}.yaml"
        if path.exists():
            # Fill in entries whose deck was missing last time; leave your edits alone.
            cur = yaml.safe_load(path.read_text())
            fresh = {st["deck"].rsplit("/", 1)[-1].rsplit(".", 1)[0].removesuffix("-vu"): st
                     for st in manifest_for(n, s, audits)["sequence"] if "deck" in st and not st.get("missing")}
            dirty = False
            for i, st in enumerate(cur["sequence"]):
                key = st.get("deck", "").rsplit("/", 1)[-1].rsplit(".", 1)[0].removesuffix("-vu")
                if st.get("missing") and key in fresh:
                    cur["sequence"][i], dirty = fresh[key], True
            if dirty:
                path.write_text(HEADER.format(n=n) + yaml.safe_dump(cur, sort_keys=False, allow_unicode=True))
                created += 1
            continue
        path.write_text(HEADER.format(n=n) + yaml.safe_dump(manifest_for(n, s, audits), sort_keys=False,
                                                            allow_unicode=True))
        created += 1
    total = sum(1 for rows in audits.values() for r in rows if r["kinds"])
    print(f"Scanned {len(decks)} decks, flagged {total} slides -> {out/'audit.md'}; "
          f"created/updated {created} manifest(s) in {mdir}")


if __name__ == "__main__":
    main()
