#!/usr/bin/env python3
"""Generate Vanderbilt 'frame' slides for every session from course.yaml.

    python slides/tools/session_slides.py            # all sessions -> slides/out/frames/
    python slides/tools/session_slides.py --session 3
    python slides/tools/session_slides.py --template # one-of-each style sheet
    add --pdf to also export PDFs (needs LibreOffice `soffice` on PATH)

Each session gets: title, agenda (3-hour run-of-show), logistics, [quiz],
Topic A divider, break, Topic B divider, synthesis prompt, next week.
A sidecar <name>.roles.json maps each role to its page number so
assemble.py can splice these pages around the adapted Penn lecture slides.
"""
import argparse
import json
import pathlib
import subprocess

import vu_slides as V

OUT = V.REPO / "slides" / "out" / "frames"


def clock(start_min):
    return f"{start_min // 60}:{start_min % 60:02d}"


def build_session(n, s, sessions):
    prs = V.new_deck()
    roles = {}

    def mark(role):
        roles[role] = len(prs.slides._sldIdLst)

    topics = s["topics"]
    a = topics[0]["title"]
    b = topics[1]["title"] if len(topics) > 1 else ""

    V.title_slide(prs, s["theme"], f"Session {n}:  {a}" + (f"  +  {b}" if b else ""),
                  V.nice_date(s["date"]))
    mark("title")

    labels = {1: f"Topic A — {a}", 3: f"Topic B — {b}"}
    rows = []
    for i, r in enumerate(V.DATA["session_template"]):
        label = labels.get(i, r["label"])
        if i == 0 and s.get("quiz"):
            label = f"Opener + {s['quiz']}"
        rows.append((f"{clock(r['at'])}–{clock(r['at'] + r['len'])}", label, i in (1, 3)))
    V.agenda_slide(prs, rows, "Today", V.short_date(s["date"]).upper())
    mark("agenda")

    # look ahead for logistics
    nxt = next((x for k, x in sessions if k == n + 1), None)
    items = []
    if nxt:
        has_reads = any(t.get("readings") for t in nxt["topics"])
        if has_reads:
            items.append(f"**Reading representations** for next week due {V.short_date(V.due_date(nxt['date']))}, "
                         f"11:59 PM on {V.C['lms_name']}")
        if nxt.get("quiz"):
            items.append(f"{nxt['quiz']} at the start of next class ({V.short_date(nxt['date'])})")
    if s.get("notes"):
        items.append(s["notes"])
    items.append(f"Slides and readings: course website and **{V.C['lms_name']}**")
    V.logistics_slide(prs, items)
    mark("logistics")

    if s.get("quiz"):
        prev = [k for k, x in sessions if x.get("quiz") and k < n]
        first = (prev[-1] if prev else 1)
        V.quiz_slide(prs, s["quiz"], f"Sessions {first}–{n - 1}")
        mark("quiz")

    V.section_slide(prs, a, "TOPIC A", "; ".join(r["title"] for r in topics[0].get("readings", [])))
    mark("topic_a")

    tmpl = V.DATA["session_template"]
    V.break_slide(prs, tmpl[2]["len"])
    mark("break")

    if b:
        V.section_slide(prs, b, "TOPIC B", "; ".join(r["title"] for r in topics[1].get("readings", [])))
        mark("topic_b")
        prompt = s.get("synthesis") or (
            f"What does “{a}” teach us about “{b}”, and where do they disagree?" if len(a + b) < 45
            else "How do today's two topics inform each other, and where do they disagree?")
        V.discussion_slide(prs, prompt, f"Synthesis · {s['theme']}")
        mark("synthesis")

    if nxt:
        bullets = []
        for t in nxt["topics"]:
            bullets.append(f"**{t['title']}**")
            bullets += [f"> {r['title']}" for r in t.get("readings", [])] or ["> No readings"]
        V.content_slide(prs, f"Next week: {nxt['theme']}", bullets, V.short_date(nxt["date"]).upper(),
                        size=24 if len(bullets) > 4 else 28)
    else:
        V.content_slide(prs, "Thank you!", ["Final exam: " + V.C["final_exam"]])
    mark("next")

    name = f"session-{n:02d}-{s['date']:%Y-%m-%d}-frames"
    return prs, roles, name


def build_template():
    prs = V.new_deck()
    V.title_slide(prs, "Lecture Title", "Session pairing or subtitle", "Wednesday, January 13")
    V.section_slide(prs, "Interdisciplinary perspectives in HCI")
    V.diagram_slide(prs, "HCI interdisciplinarity", [
        "So far, we've mostly discussed **engineering**-style contributions to HCI. These involve "
        "envisioning and creating new technological approaches to human-computer interaction.",
        "But, as we proceed through the course, we will encounter contributions that come from "
        "several other perspectives, including:",
        "> Psychology & Social Sciences", "> Design", "> Theory"])
    V.content_slide(prs, "Content slide title", [
        "Body text is Gill Sans Light on the slate background, with **key terms** in bold pale blue.",
        "A second paragraph, then indented items:", "> First item", "> Second item"])
    V.section_slide(prs, "Section divider", "TOPIC A", "Readings can be listed under the title")
    V.agenda_slide(prs, [("0:00–0:15", "Opener", False), ("0:15–1:25", "Topic A", True),
                         ("1:25–1:40", "Break", False), ("1:40–2:45", "Topic B", True),
                         ("2:45–3:00", "Synthesis", False)], kicker="WED JAN 13")
    V.discussion_slide(prs, "A discussion prompt goes here?", "Author, Venue Year")
    V.break_slide(prs)
    V.quiz_slide(prs, "Quiz 1", "Sessions 1–3")
    return prs


def to_pdf(pptx_path):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(pptx_path.parent),
                    str(pptx_path)], check=True, capture_output=True)
    return pptx_path.with_suffix(".pdf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", type=int)
    ap.add_argument("--template", action="store_true")
    ap.add_argument("--pdf", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    if args.template:
        path = V.REPO / "slides" / "template" / "CS8395-template.pptx"
        build_template().save(path)
        print("wrote", path)
        if args.pdf:
            print("wrote", to_pdf(path))
        return

    sessions = list(V.class_sessions())
    for n, s in sessions:
        if args.session and n != args.session:
            continue
        prs, roles, name = build_session(n, s, sessions)
        path = OUT / f"{name}.pptx"
        prs.save(path)
        (OUT / f"{name}.roles.json").write_text(json.dumps(roles, indent=1))
        if args.pdf:
            to_pdf(path)
        print("wrote", path)


if __name__ == "__main__":
    main()
