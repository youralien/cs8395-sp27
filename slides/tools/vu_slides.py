"""Shared drawing code for Vanderbilt CS 8395-04 slides.

Style matches the Penn CIS 7000 decks: every slide sits on a slate blue-gray
background (RGB 85,102,124); section dividers use a large pale-blue Gill Sans
title; content slides use a large white bold title with Gill Sans Light body
text, **bold** phrases in pale blue, and gray shapes for diagrams.

All colors and fonts come from `brand:` in course.yaml. Output is 16:9 .pptx,
which Keynote opens directly.
"""
import datetime as dt
import pathlib
import re

import yaml
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

REPO = pathlib.Path(__file__).resolve().parents[2]
DATA = yaml.safe_load((REPO / "course.yaml").read_text())
C, B = DATA["course"], DATA["brand"]
W, H = Inches(13.333), Inches(7.5)


def rgb(hexstr):
    return RGBColor.from_string(hexstr.lstrip("#").upper())


BG, TEXT, HI, SHAPE = (rgb(B[k]) for k in ("bg", "title", "highlight", "shape"))
TITLE_FONT = B.get("title_font", "Gill Sans")
BODY_FONT = B.get("body_font", "Gill Sans Light")

# Type scale (points), measured from the reference slides.
DIVIDER_PT, TITLE_PT, BODY_PT, SMALL_PT = 72, 72, 28, 18
LEFT = Inches(0.62)
TEXT_W = W - 2 * LEFT


def new_deck():
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    return prs


def _blank(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    return s


def _style(run, size, color, font, bold=False):
    run.font.size, run.font.color.rgb, run.font.name, run.font.bold = Pt(size), color, font, bold


def _add_rich(p, text, size, color=TEXT, font=BODY_FONT, bold=False):
    """Add text to paragraph p; **phrase** becomes bold pale-blue emphasis."""
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if not part:
            continue
        r = p.add_run()
        r.text = part
        if i % 2:
            _style(r, size, HI, TITLE_FONT, True)
        else:
            _style(r, size, color, font, bold)


def _textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.02)
    return tf


def _text(slide, x, y, w, h, text, size=BODY_PT, color=TEXT, font=BODY_FONT, bold=False,
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=None):
    tf = _textbox(slide, x, y, w, h, anchor)
    for i, line in enumerate(text if isinstance(text, list) else [text]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line_spacing:
            p.line_spacing = line_spacing
        _add_rich(p, line, size, color, font, bold)
    return tf


def _body(slide, items, x=LEFT + Inches(0.06), y=Inches(1.85), w=TEXT_W, h=Inches(5.2), size=BODY_PT):
    """Paragraphs, no bullets (as in the reference). Items starting with '> ' are indented."""
    tf = _textbox(slide, x, y, w, h)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        indent = item.startswith("> ")
        p.space_after = Pt(8 if indent else 14)
        p.line_spacing = 0.95
        _add_rich(p, ("  " + item[2:]) if indent else item, size)
    return tf


def fit_pt(text, size, width_in, min_pt=36):
    """Shrink a one-line title until it fits (Gill Sans averages ~0.5 em per character)."""
    while size > min_pt and len(text) * 0.56 * size / 72 > width_in:
        size -= 2
    return size


def _title(slide, title, size=TITLE_PT):
    size = fit_pt(title, size, 11.8)
    _text(slide, LEFT, Inches(0.3), TEXT_W, Inches(1.42), title, size=size, color=TEXT,
          font=TITLE_FONT, bold=True, anchor=MSO_ANCHOR.BOTTOM, line_spacing=0.9)


def _kicker(slide, text, y=Inches(0.35)):
    _text(slide, LEFT, y, TEXT_W, Inches(0.4), text, size=SMALL_PT, color=SHAPE, font=TITLE_FONT, bold=True)


def _notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def diamond(slide, cx, cy, size, label, label_pt=26):
    """Gray diamond with pale-blue bold label, centered at (cx, cy)."""
    s = slide.shapes.add_shape(MSO_SHAPE.DIAMOND, cx - size // 2, cy - size // 2, size, size)
    s.fill.solid()
    s.fill.fore_color.rgb = SHAPE
    s.line.fill.background()
    s.shadow.inherit = False
    # Label in its own box, wider than the diamond, so long words don't wrap (as in the reference).
    s = slide.shapes.add_textbox(cx - size * 3 // 4, cy - size // 2, size * 3 // 2, size)
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    for i, line in enumerate(label.split("\n")):
        if i:
            p = tf.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = line
        _style(r, label_pt, HI, TITLE_FONT, True)
    return s


# ------------------------------------------------------------------ layouts
def section_slide(prs, title, kicker="", subtitle=""):
    """Section divider: pale-blue title, left-aligned, vertically centered."""
    s = _blank(prs)
    if kicker:
        _kicker(s, kicker, Inches(2.0))
    size = fit_pt(title, DIVIDER_PT, 11.2 * 2, 44)   # up to two lines
    _text(s, LEFT, Inches(2.35), Inches(11.2), Inches(2.6), title, size=size, color=HI,
          font=TITLE_FONT, bold=True, anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.92)
    if subtitle:
        _text(s, LEFT, Inches(5.15), Inches(11.2), Inches(1.6), subtitle, size=20, color=TEXT)
    return s


def title_slide(prs, title, subtitle="", date_line="", notes=None):
    s = section_slide(prs, title, f"{C['code']} · {C['title']}")
    who = ", ".join(i["name"] for i in C["instructors"])
    lines = ([subtitle] if subtitle else []) + [f"{who} · {C['university']}" + (f" · {date_line}" if date_line else "")]
    _text(s, LEFT, Inches(5.15), Inches(11.5), Inches(1.4), lines, size=24, color=TEXT)
    if notes:
        _notes(s, notes)
    return s


def content_slide(prs, title, items, kicker=None, size=BODY_PT):
    s = _blank(prs)
    if kicker:
        _kicker(s, kicker)
    _title(s, title)
    _body(s, items, size=size)
    return s


def agenda_slide(prs, rows, title="Today", kicker=None):
    """rows: (time, label, highlight). Highlighted rows show the label in bold pale blue."""
    s = _blank(prs)
    if kicker:
        _kicker(s, kicker)
    _title(s, title)
    y = Inches(2.05)
    for t, label, hi in rows:
        _text(s, LEFT + Inches(0.06), y, Inches(2.6), Inches(0.8), t, size=26, color=HI, font=TITLE_FONT, bold=True)
        _text(s, LEFT + Inches(2.8), y, Inches(9.4), Inches(0.8), f"**{label}**" if hi else label, size=26)
        y += Inches(0.86)
    return s


def logistics_slide(prs, items, title="Logistics"):
    return content_slide(prs, title, items)


def discussion_slide(prs, prompt, source=""):
    s = _blank(prs)
    _kicker(s, "DISCUSS", Inches(1.3))
    _text(s, LEFT, Inches(1.75), Inches(11.4), Inches(3.8), prompt, size=48, color=HI, font=TITLE_FONT,
          bold=True, line_spacing=0.95)
    if source:
        _text(s, LEFT, Inches(5.9), Inches(11.4), Inches(0.6), source, size=SMALL_PT, color=TEXT)
    return s


def break_slide(prs, minutes=15):
    return section_slide(prs, f"{minutes}-minute break", subtitle="Stretch, refill, come back with a question.")


def quiz_slide(prs, name, covers=""):
    sub = "Closed notes · phones away · 15 minutes" + (f"\nCovers {covers}" if covers else "")
    return section_slide(prs, name, subtitle=sub.split("\n"))


def diagram_slide(prs, title, items, labels=("Design", "Theory", "Engineering", "Psych/Social\nScience")):
    """Reference layout: title, text on the left, four gray diamonds on the right."""
    s = _blank(prs)
    _title(s, title)
    _body(s, items, w=Inches(7.1))
    d, cx, cy, off = Inches(2.3), Inches(10.66), Inches(4.47), Inches(1.52)
    for (dx, dy), lab in zip([(0, -1), (-1, 0), (1, 0), (0, 1)], labels):
        diamond(s, cx + dx * off, cy + dy * off, d, lab)
    return s


# ------------------------------------------------------------------ helpers
def class_sessions():
    """Yield (number, session) for meetings, skipping no-class weeks."""
    n = 0
    for s in DATA["sessions"]:
        if s.get("no_class"):
            continue
        n += 1
        yield n, s


def nice_date(d):
    return d.strftime("%A, %B ") + str(d.day)


def short_date(d):
    return d.strftime("%a %b ") + str(d.day)


def due_date(d):
    return d - dt.timedelta(days=1)


# ------------------------------------------------------------------ diagram boxes
DARK_TEXT = RGBColor(0x1F, 0x2D, 0x40)


def box(slide, x, y, w, h, text, style="shape", size=16, label=None, align=PP_ALIGN.LEFT):
    """Rounded box. style: shape (gray), hi (pale blue), ghost (outline), dashed (obstacle)."""
    from pptx.enum.dml import MSO_LINE_DASH_STYLE
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    s.adjustments[0] = 0.08
    s.shadow.inherit = False
    fill, color = {"shape": (SHAPE, DARK_TEXT), "hi": (HI, DARK_TEXT),
                   "ghost": (None, TEXT), "dashed": (None, HI)}[style]
    if fill is None:
        s.fill.background()
        s.line.color.rgb = SHAPE if style == "dashed" else HI
        s.line.width = Pt(1.25)
        if style == "dashed":
            s.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
        s.line.fill.background()
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.12)
    tf.margin_top = tf.margin_bottom = Inches(0.05)
    p = tf.paragraphs[0]
    p.alignment = align
    if label:
        r = p.add_run()
        r.text = label.upper()
        _style(r, 13, BG if style in ("shape", "hi") else SHAPE, TITLE_FONT, True)
        p = tf.add_paragraph()
        p.alignment = align
    for i, line in enumerate(text.split("\n")):
        if i:
            p = tf.add_paragraph()
            p.alignment = align
        _add_rich(p, line, size, color, BODY_FONT if style in ("ghost", "dashed") else TITLE_FONT)
    return s


def arrow(slide, x1, y1, x2, y2):
    from pptx.enum.shapes import MSO_CONNECTOR
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    c.line.color.rgb = SHAPE
    c.line.width = Pt(2)
    ln = c.line._get_or_add_ln()
    from pptx.oxml.ns import qn
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle"})
    ln.append(tail)
    return c


def pairs_slide(prs, title, label, items, kicker=None):
    """Approach -> obstacle rows (gray box, arrow, dashed box)."""
    s = _blank(prs)
    if kicker:
        _kicker(s, kicker)
    _title(s, title)
    _text(s, LEFT, Inches(1.85), Inches(12), Inches(0.5), f"**{label}**", size=24)
    n = len(items)
    rh = min(Inches(1.15), int((Inches(7.1) - Inches(2.5)) / n) - Inches(0.12))
    y = Inches(2.5)
    for it in items:
        box(s, LEFT, y, Inches(5.4), rh, it["approach"], "shape", 17)
        arrow(s, LEFT + Inches(5.45), y + rh // 2, LEFT + Inches(6.05), y + rh // 2)
        box(s, LEFT + Inches(6.1), y, Inches(5.95), rh, "✕ " + it["obstacle"], "dashed", 16)
        y += rh + Inches(0.12)
    return s
