#!/usr/bin/env python3
"""Session 1, Topic B lecture: Schemas & Representations for HCI Contributions.

    python slides/tools/lecture_schemas.py [--pdf]

Writes slides/source/vu/schemas-and-representations.pptx (+ .pdf). The Mobi
slides are drawn from schemas/mobi-approach-tree.yaml, so edits there flow
into the deck and the website.
"""
import argparse
import subprocess

import yaml
from pptx.util import Inches

import vu_slides as V
from vu_slides import box, arrow, LEFT

T = yaml.safe_load((V.REPO / "schemas" / "mobi-approach-tree.yaml").read_text())
OUT = V.REPO / "slides" / "source" / "vu" / "schemas-and-representations.pptx"


def anatomy(prs):
    s = V._blank(prs)
    V._title(s, "Anatomy of an approach tree")
    cx, w = Inches(6.67), Inches(7.4)
    rows = [("Class of problems", "hi"), ("Farther & closer approaches  →  obstacles", "shape"),
            ("New understanding  →  research question", "hi")]
    y = Inches(1.95)
    for text, st in rows:
        box(s, cx - w // 2, y, w, Inches(0.62), f"{text}", st, 22, align=V.PP_ALIGN.CENTER)
        arrow(s, cx, y + Inches(0.62), cx, y + Inches(0.88))
        y += Inches(0.88)
    lw = Inches(5.0)
    box(s, cx - lw - Inches(0.25), y, lw, Inches(0.95), "Conceptual approach\n+ theory, argument", "hi", 22,
        align=V.PP_ALIGN.CENTER)
    box(s, cx + Inches(0.25), y, lw, Inches(0.95), "Technical approach\n+ obstacles, argument", "hi", 22,
        align=V.PP_ALIGN.CENTER)
    arrow(s, cx + Inches(0.25), y + Inches(0.48), cx - Inches(0.25), y + Inches(0.48))
    V._text(s, cx - Inches(0.6), y + Inches(0.98), Inches(1.2), Inches(0.4), "realizes", 13,
            V.SHAPE, align=V.PP_ALIGN.CENTER)
    y2 = y + Inches(1.35)
    arrow(s, cx - lw // 2 - Inches(0.25), y + Inches(0.95), cx - Inches(1), y2)
    arrow(s, cx + lw // 2 + Inches(0.25), y + Inches(0.95), cx + Inches(1), y2)
    box(s, cx - w // 2, y2, w, Inches(0.62), "System  +  empirical findings", "shape", 22, align=V.PP_ALIGN.CENTER)
    return s


def build():
    prs = V.new_deck()
    V.section_slide(prs, "Schemas & representations", "TOPIC B",
                    ["for HCI research contributions", "Wobbrock & Kientz 2016 · Zhang et al. 2012 (Mobi)"])
    V.content_slide(prs, "Why representations?", [
        "Reading a paper well means saying **what kind of contribution** it makes and **why it holds up**.",
        "A **schema** gives that thinking a shape: the questions you must answer about any paper of a given kind.",
        "A **visual representation** makes your reading something you can inspect, compare across papers, and argue about.",
        "Before you can say what is out of scope for a paper, you need to know which kind of contribution it is."])

    s = V._blank(prs)
    V._title(s, "Seven kinds of HCI contribution")
    types = [("Empirical", "new knowledge from observation or experiment"), ("Artifact", "systems, tools, techniques, designs"),
             ("Methodological", "new ways to do research or measure"), ("Theoretical", "concepts, models, frameworks"),
             ("Dataset", "corpora and benchmarks"), ("Survey", "organized synthesis of a literature"),
             ("Opinion", "arguments to change the field's mind")]
    for i, (name, desc) in enumerate(types):
        col, row = i % 4, i // 4
        box(s, LEFT + col * Inches(3.03), Inches(2.0) + row * Inches(2.1), Inches(2.85), Inches(1.85), desc,
            "shape", 19, label=name)
    V._text(s, LEFT + 3 * Inches(3.03), Inches(4.25), Inches(2.85), Inches(1.6),
            "Wobbrock & Kientz, Interactions 2016", 15, V.HI)

    s = V._blank(prs)
    V._title(s, "Which representation?")
    cols = [("Approach tree", "hi", "Novel interactive or engineering **systems**: map the problem, why prior approaches fail, and how the new approach gets around them."),
            ("SPHERE card", "shape", "Systems or **AI components** whose claims rest on a strong empirical or technical evaluation."),
            ("Commentary", "ghost", "Empirical, theoretical, methodological, and opinion papers: **reflect, synthesize, look ahead**.")]
    for i, (name, st, desc) in enumerate(cols):
        x = LEFT + i * Inches(4.08)
        box(s, x, Inches(2.0), Inches(3.85), Inches(0.8), name, st, 24, align=V.PP_ALIGN.CENTER)
        V._text(s, x, Inches(3.0), Inches(3.85), Inches(3.4), desc, 22)
    V._text(s, LEFT, Inches(6.55), Inches(12), Inches(0.5),
            "Each reading on the schedule is tagged with the one to submit.", 18, V.SHAPE)

    V.section_slide(prs, "Approach trees", subtitle="What a systems paper accomplishes, and why it was needed")
    anatomy(prs)

    V.section_slide(prs, "Worked example: Mobi", "APPROACH TREE",
                    f"{T['paper']} · {T['authors']} · {T['venue']}")
    V.content_slide(prs, "1–2 · Field and class of problems", [
        f"**At issue in the field:** {T['field']}.",
        f"**Class of problems:** {T['problem_class']}.",
        f"**Desired outcome:** {T['desired_outcome']}.",
        "> Beyond itineraries: essays with balanced viewpoints, event schedules, meal plans, layouts"], "MOBI")
    V.pairs_slide(prs, "3 · Farther approach", T["farther"]["label"], T["farther"]["approaches"], "MOBI")
    V.pairs_slide(prs, "4 · Closer approach", T["closer"]["label"], T["closer"]["approaches"], "MOBI")
    s = V.content_slide(prs, "5 · New understanding → question", [f"**New understanding needed:** {T['new_understanding']}."], "MOBI")
    V._text(s, LEFT, Inches(3.6), Inches(11.6), Inches(2.6), T["research_question"], 40, V.HI, V.TITLE_FONT, True)
    c = T["conceptual"]
    V.content_slide(prs, "6 · Conceptual approach", [f"**Approach:** {c['approach']}."] +
                    [f"> {x}" for x in c["theories"]] + [f"**Why it works:** {c['argument']}."], "MOBI", size=24)
    k = T["technical"]
    s = V.pairs_slide(prs, "7 · Technical approach", "Need: steer contributions toward the global constraints",
                      k["approaches"][:2], "MOBI")
    box(s, LEFT, Inches(5.55), Inches(12.05), Inches(1.15), k["approach"], "hi", 20, label="New technique")
    m = T["implementation"]
    s = V._blank(prs)
    V._kicker(s, "MOBI")
    V._title(s, "From approach to system to findings")
    for i, (lab, txt) in enumerate([("Practical problem", m["practical_problem"]), ("System", m["system"]),
                                    ("Empirical findings", m["findings"])]):
        box(s, LEFT + i * Inches(4.08), Inches(2.1), Inches(3.85), Inches(2.9), txt, "shape", 18, label=lab)
    V._text(s, LEFT, Inches(5.4), Inches(12), Inches(1.4),
            f"**Realizes the concept:** {k['realizes']}.", 22)

    V.content_slide(prs, "Check your tree", [
        "Is the practical problem clearly an **instance** of the class?",
        "Is the class **broad** enough to include other problems, yet **scoped** so the approach covers all of it?",
        "Does each new approach overcome an **obstacle** prior approaches can't?",
        "Does the technical approach **realize** the conceptual one in a new way?",
        "Do the findings support the claims for this problem, and **suggest they hold for the class**?"], size=24)
    V.discussion_slide(prs, "Is Mobi's class of problems scoped right? Name a task in the class that Mobi wouldn't solve.",
                       "Build-it-together exercise")
    V.content_slide(prs, "Coming up: SPHERE cards (Session 3)", [
        "For systems whose claims rest on **evaluation**: what was evaluated, how, by whom, when, and how the evaluation was validated.",
        "> sphere-eval.github.io: build a card, browse annotated papers",
        "First SPHERE card: Bylinskii et al., due before Session 4."])
    nxt = next(s for n, s in V.class_sessions() if n == 2)
    items = []
    for t in nxt["topics"]:
        for r in t.get("readings", []):
            tag = {"approach-tree": "approach tree", "sphere": "SPHERE card"}.get(r.get("schema"), "commentary")
            items.append(f"**{tag.capitalize()}:** {r['title']}")
    V.content_slide(prs, f"Due {V.short_date(V.due_date(nxt['date']))}, 11:59 PM", items,
                    "FOR NEXT WEEK", size=22)
    return prs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    build().save(OUT)
    print("wrote", OUT)
    if a.pdf:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(OUT.parent), str(OUT)],
                       check=True, capture_output=True)
        print("wrote", OUT.with_suffix(".pdf"))
