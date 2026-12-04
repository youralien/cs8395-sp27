#!/usr/bin/env python3
"""Build the course website from ../course.yaml into ./public/.

    pip install pyyaml
    python site/build.py            # writes site/public/*.html + calendar.ics
    python -m http.server -d site/public 8000   # preview at localhost:8000

Pages: index.html (home/syllabus), schedule.html, commentary.html, calendar.ics
"""
import datetime as dt
import html
import pathlib
import shutil
import urllib.parse

import yaml

ROOT = pathlib.Path(__file__).resolve().parent
DATA = yaml.safe_load((ROOT.parent / "course.yaml").read_text())
C, B = DATA["course"], DATA["brand"]
OUT = ROOT / "public"
e = html.escape


def scholar(title):
    return "https://scholar.google.com/scholar?q=" + urllib.parse.quote(title)


def fmt_date(d):
    return d.strftime("%a %b ") + str(d.day)


def clock(minutes):
    return f"{minutes // 60}:{minutes % 60:02d}"


def page(title, active, body):
    nav = "".join(
        f'<a href="{href}"{" class=on" if key == active else ""}>{label}</a>'
        for key, href, label in [
            ("home", "index.html", "Home"),
            ("schedule", "schedule.html", "Schedule &amp; Readings"),
            ("representations", "representations.html", "Representations"),
        ]
    )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · {e(C['code'])}</title>
<link rel="stylesheet" href="style.css">
</head><body>
<header><div class="wrap">
  <a class="brand" href="index.html"><span class="code">{e(C['code'])}</span> {e(C['title'])}</a>
  <nav>{nav}</nav>
</div></header>
<main class="wrap">{body}</main>
<footer class="wrap">{e(C['university'])} · {e(C['term'])} ·
  Adapted from <a href="{e(C['acknowledgement_url'])}">Penn CIS 7000</a></footer>
</body></html>"""


# ---------------------------------------------------------------- home
def home():
    people = "".join(
        f"<li><b>{e(i['name'])}</b> · <a href='mailto:{e(i['email'])}'>{e(i['email'])}</a></li>"
        for i in C["instructors"]
    ) + "".join(
        f"<li><b>{e(s['name'])}</b> ({e(s.get('role', ''))}) · {e(s.get('email', ''))}</li>"
        for s in C.get("staff", [])
    )
    runshow = "".join(
        f"<tr><td class=t>{clock(r['at'])}–{clock(r['at'] + r['len'])}</td><td>{e(r['label'])}</td></tr>"
        for r in DATA["session_template"]
    )
    grading = "".join(
        f"<tr><td>{e(g['item'])}</td><td class=w>{g['weight']}%</td><td>{e(g['note'])}</td></tr>"
        for g in DATA["grading"]
    )
    policies = "".join(f"<h3>{e(p['title'])}</h3><p>{e(p['body'])}</p>" for p in DATA["policies"])
    body = f"""
<section class="hero">
  <p class="kicker">{e(C['code'])} · {e(C['term'])}</p>
  <h1>{e(C['title'])}</h1>
  <p class="lede">{e(C['description'])}</p>
</section>
<div class="facts">
  <div><span>When</span>{e(C['meeting'])}</div>
  <div><span>Where</span>{e(C['room'])}</div>
  <div><span>Office hours</span>{e(C['office_hours'])}</div>
  <div><span>Final exam</span>{e(C['final_exam'])}</div>
</div>
<p><a class="btn" href="schedule.html">Schedule &amp; readings →</a>
   <a class="btn ghost" href="{e(C['lms_url'])}">{e(C['lms_name'])} →</a>
   <a class="btn ghost" href="calendar.ics">Add to calendar (.ics)</a></p>
<h2>Teaching staff</h2><ul class="plain">{people}</ul>
<h2>How a session runs</h2><p>{e(C['format'])}</p>
<table class="runshow">{runshow}</table>
<h2>Grading</h2><table class="grading"><tr><th>Component</th><th>Weight</th><th>Details</th></tr>{grading}</table>
<h2>Policies</h2>{policies}
<h2>Acknowledgement</h2><p>{e(C['acknowledgement'])}
  <a href="{e(C['acknowledgement_url'])}">See the original course.</a></p>
"""
    return page("Home", "home", body)


# ---------------------------------------------------------------- schedule
SCHEMA = {"commentary": ("Commentary", "commentary"), "approach-tree": ("Approach tree", "approach-tree"),
          "sphere": ("SPHERE card", "sphere")}


def reading_li(r):
    link = r.get("link") or scholar(r["title"])
    sc = SCHEMA.get(r.get("schema", "commentary"))
    chip = f"<a class='chip {sc[1]}' href='representations.html#{sc[1]}'>{sc[0]}</a> " if sc else ""
    tag = "" if r.get("link") else ' <span class="muted" title="Links to a Google Scholar search until a Brightspace link is added">↗ Scholar</span>'
    note = f" <span class=muted>— {e(r['note'])}</span>" if r.get("note") else ""
    return (f"<li>{chip}<a href='{e(link)}'><i>{e(r['title'])}</i></a>. {e(r['authors'].rstrip('.'))}. "
            f"{e(r['venue'])}.{note}{tag}</li>")


def schedule():
    rows, n = [], 0
    today = dt.date.today()
    for s in DATA["sessions"]:
        d = s["date"]
        if s.get("no_class"):
            rows.append(f"<article class='session off'><div class=date>{fmt_date(d)}</div>"
                        f"<div class=body><p>{e(s['no_class'])}</p></div></article>")
            continue
        n += 1
        badges = f"<span class=badge>{e(s['quiz'])}</span>" if s.get("quiz") else ""
        due = (d - dt.timedelta(days=1)).strftime("%a %b ") + str((d - dt.timedelta(days=1)).day)
        topics = []
        for i, t in enumerate(s["topics"]):
            half = "AB"[i] if i < 2 else str(i + 1)
            guest = f" <span class=guest>{e(t['guest'])}</span>" if t.get("guest") else ""
            reads = "".join(reading_li(r) for r in t.get("readings", []))
            reads = f"<ul>{reads}</ul>" if reads else "<p class=muted>No readings.</p>"
            topics.append(f"<div class=topic><h4><span class=half>{half}</span>{e(t['title'])}{guest}</h4>{reads}</div>")
        has_reading = any(t.get("readings") and t.get("commentary", True) for t in s["topics"])
        duebox = f"<p class=due>Representations due {due}, 11:59 PM on {e(C['lms_name'])}</p>" if has_reading else ""
        notes = f"<p class=note>{e(s['notes'])}</p>" if s.get("notes") else ""
        cls = "session past" if d < today else "session"
        rows.append(f"""<article class="{cls}" id="s{n}">
  <div class=date>{fmt_date(d)}<small>Session {n}</small></div>
  <div class=body><h3>{e(s['theme'])} {badges}</h3>{notes}{duebox}{''.join(topics)}</div>
</article>""")
    body = f"""<h1>Schedule &amp; Readings</h1>
<p>Dates are class meetings (Wednesdays, three hours). For each reading, make the
<a href="representations.html">representation</a> its tag names (commentary, approach tree, or SPHERE card), due
<b>11:59 PM the Tuesday before</b> class. Each session pairs two topics, <b>A</b> before the break and <b>B</b> after.</p>
{''.join(rows)}"""
    return page("Schedule", "schedule", body)


# ---------------------------------------------------------------- representations
TREE = yaml.safe_load((ROOT.parent / "schemas" / "mobi-approach-tree.yaml").read_text())


def pairs(items):
    return "".join(f"<div class=pair><div class=ap>{e(x['approach'])}</div><div class=ob>✕ {e(x['obstacle'])}</div></div>"
                   for x in items)


def approach_tree(t):
    c, k, m = t["conceptual"], t["technical"], t["implementation"]
    return f"""<figure class="tree">
<figcaption><b>Approach tree:</b> <i>{e(t['paper'])}</i> ({e(t['system'])}), {e(t['authors'])}, {e(t['venue'])}</figcaption>
<div class="row"><div class="node"><span>1 · At issue in the field</span>{e(t['field'])}</div></div>
<div class="row"><div class="node key"><span>2 · Class of problems</span>{e(t['problem_class'])}
  <small>Desired outcome: {e(t['desired_outcome'])}</small></div></div>
<div class="row two">
  <div class="branch"><div class="node"><span>3 · Farther approach</span>{e(t['farther']['label'])}</div>{pairs(t['farther']['approaches'])}</div>
  <div class="branch"><div class="node"><span>4 · Closer approach</span>{e(t['closer']['label'])}</div>{pairs(t['closer']['approaches'])}</div>
</div>
<div class="row"><div class="node"><span>5a · New understanding needed</span>{e(t['new_understanding'])}</div></div>
<div class="row"><div class="node rq"><span>5b · Research question</span>{e(t['research_question'])}</div></div>
<div class="row two">
  <div class="branch"><div class="node key"><span>6a · Conceptual approach</span>{e(c['approach'])}</div>
    <div class="node sub"><span>6b · Theories & principles</span><ul>{''.join(f'<li>{e(x)}</li>' for x in c['theories'])}</ul></div>
    <div class="node sub"><span>6c · Argument</span>{e(c['argument'])}</div>
    <div class="node sub"><span>6d · Conceptual contribution</span>{e(c['contribution'])}</div></div>
  <div class="branch"><div class="node"><span>7 · Technical need</span>{e(k['need'])}</div>{pairs(k['approaches'])}
    <div class="node key"><span>7a · Technical approach</span>{e(k['approach'])}</div>
    <div class="node sub"><span>7c · Argument</span>{e(k['argument'])}</div>
    <div class="node sub"><span>7d · How it realizes 6a</span>{e(k['realizes'])}</div></div>
</div>
<div class="row three">
  <div class="node"><span>Practical problem</span>{e(m['practical_problem'])}</div>
  <div class="node"><span>System</span>{e(m['system'])}</div>
  <div class="node"><span>Empirical findings</span>{e(m['findings'])}</div>
</div>
</figure>"""


def representations():
    body = f"""<h1>Representations of Research Contributions</h1>
<p class=lede>Reading a paper well means being able to say <b>what kind of contribution it makes</b> and
<b>why that contribution holds up</b>. Schemas give that thinking a shape, and a visual representation of the
schema makes it something you can inspect, compare, and argue about. In this course, every reading
gets one representation. The schedule tags each reading with the one to use.</p>

<h2>Step 1: Name the contribution type</h2>
<p>Before choosing a schema, decide what the paper actually contributes. We use the seven contribution types from
Wobbrock &amp; Kientz, <i>Research Contributions in Human-Computer Interaction</i> (Interactions, 2016), which we read in Session 1:</p>
<div class=types>
 <div><b>Empirical</b>new knowledge from observation or experiment</div>
 <div><b>Artifact</b>a new system, tool, technique, or design</div>
 <div><b>Methodological</b>a new way to do research or measure something</div>
 <div><b>Theoretical</b>concepts, models, or frameworks that explain or predict</div>
 <div><b>Dataset</b>a corpus or benchmark others can use</div>
 <div><b>Survey</b>an organized synthesis of a body of work</div>
 <div><b>Opinion</b>an argument meant to change how the field thinks</div>
</div>
<p>Many papers make more than one. Ask which contribution the paper's main claims depend on, and what is out of scope for it.</p>

<h2>Step 2: Pick the matching schema</h2>
<div class=chooser>
 <a href="#approach-tree" class="choice"><span class="chip approach-tree">Approach tree</span>
   <b>Novel interactive or engineering systems</b>The artifact itself is new. Map the problem, why prior approaches fail, and how the
   conceptual and technical approaches get around those failures.</a>
 <a href="#sphere" class="choice"><span class="chip sphere">SPHERE card</span>
   <b>Systems or AI components whose claims rest on evaluation</b>A strong empirical evaluation, or a new technical or AI component that warrants a
   technical evaluation. Document what was evaluated, how, by whom, when, and how the evaluation was validated.</a>
 <a href="#commentary" class="choice"><span class="chip commentary">Commentary</span>
   <b>Empirical, theoretical, methodological, and opinion papers</b>Essays, studies, frameworks, and critiques: reflect on the argument,
   synthesize what holds up, and look ahead.</a>
</div>
<p class=muted>A systems paper can deserve both an approach tree and a SPHERE card. The schedule names the one to submit,
and you're welcome to add the other.</p>

<h2 id="approach-tree"><span class="chip approach-tree">Approach tree</span> What a systems paper accomplishes</h2>
<p>An approach tree traces a systems paper's argument from top to bottom. It starts with a <b>class of problems</b> the field cares about,
then walks down through <b>farther</b> and <b>closer</b> approaches others have tried and the <b>obstacles</b> each one hits. That leads to the
<b>new understanding</b> needed and the <b>research question</b>. From there, the tree splits into a <b>conceptual approach</b>
(grounded in theory) and a <b>technical approach</b> that makes the conceptual approach possible, and ends with the concrete system and findings.
A good tree lets a newcomer grasp the contribution from the tree alone.</p>
<p>We learn the schema through one worked example: <b>Mobi</b>, from <i>Human Computation Tasks with Global Constraints</i> (CHI 2012).</p>
{approach_tree(TREE)}
<h3>How to make one</h3>
<ol>
 <li><b>Problem:</b> find the class of problems (look for “an important class of tasks…”), then the research question (“how can we…”).</li>
 <li><b>Landscape:</b> from the related work, list two to four existing approaches, each paired with the obstacle that stops it. Include implied obstacles.</li>
 <li><b>Conceptual:</b> state the new understanding needed, the theories the approach draws on, the conceptual approach, and the argument for why it works.</li>
 <li><b>Technical:</b> state the technical need, the obstacles existing techniques face, the technical approach, and how it realizes the conceptual approach.</li>
 <li><b>Links:</b> connect the practical problem, the system's features, and the empirical findings back to the claims.</li>
</ol>
<h3>Check it</h3>
<ul class=checks>
 <li>Is the practical problem clearly an instance of the class of problems?</li>
 <li>Is the class broad enough to include other problems, but scoped so that the approach addresses the whole class?</li>
 <li>Does each new approach address an obstacle that prior approaches can't?</li>
 <li>Does the technical approach realize the conceptual approach in a new way?</li>
 <li>Do the empirical findings support the conceptual and technical claims for this problem, and suggest they hold for the whole class?</li>
</ul>
<p><b>Submit:</b> a one-page visual tree (PDF or image) drawn in any tool: slides, a whiteboard, or paper.
A rough tree is fine; getting the logic right matters more than polish.</p>

<h2 id="sphere"><span class="chip sphere">SPHERE card</span> How the evaluation supports the claims</h2>
<p>For systems papers with a strong empirical evaluation, or with a new technical or AI component that warrants a technical evaluation, we use
<a href="https://sphere-eval.github.io/">SPHERE: An Evaluation Card for Human-AI Systems</a>
(Ma, Zhao, Zhao, Si, Yang, Louie, Reiter, Yang &amp; Wu). It asks five questions:</p>
<table class=grading>
<tr><td class=w>What</td><td>is being evaluated: the system or the model, and for which design goals (effectiveness, efficiency, satisfaction)?</td></tr>
<tr><td class=w>How</td><td>is it evaluated: intrinsic or extrinsic, quantitative or qualitative?</td></tr>
<tr><td class=w>Who</td><td>participates: experts or users, or automated evaluation (static or generative)?</td></tr>
<tr><td class=w>When</td><td>does it happen: immediate, short-term, or long-term?</td></tr>
<tr><td class=w>Meta</td><td>How is the evaluation itself validated (validity and reliability)?</td></tr>
</table>
<p><b>Submit:</b> the card exported from the <a href="https://sphere-eval.github.io/">SPHERE interface</a>, plus one or two paragraphs
on whether the evaluation is enough to support the paper's main claim, and what you would add or change.
Before your first card, browse the site's annotated papers.</p>

<h2 id="commentary"><span class="chip commentary">Commentary</span> A critical reflection</h2>
<p>A commentary is a short critical reflection, about <b>three to four paragraphs</b> per reading. Skip summary, nitpicks, limitations the authors
already list, judging a paper by the wrong yardstick (such as asking an essay for a user study), and verdicts you don't explain. Instead:</p>
<ol>
 <li><b>Reflect.</b> In a sentence or two, name the core idea and the contribution type, and why the idea made sense to the authors at the time.</li>
 <li><b>Synthesize.</b> How convincing is it? What is the real insight? Where you're unconvinced, say what would strengthen the case on its own terms.</li>
 <li><b>Look ahead.</b> What follows from it? Propose follow-up research or ideas. This is the step people most often skip.</li>
</ol>

<h2>Grading (all three)</h2>
<table class="grading">
<tr><td class=w>✓−</td><td>Surface-level: summary, likes and dislikes, a mismatched schema, or signs you didn't finish the reading.</td></tr>
<tr><td class=w>✓</td><td>Solid: you understand the contribution, and your representation is complete and internally consistent.</td></tr>
<tr><td class=w>✓+</td><td>Exceptional and rare: the representation shows something about the paper the authors themselves didn't make explicit.</td></tr>
</table>
<p>Submit on <a href="{e(C['lms_url'])}">{e(C['lms_name'])}</a> by <b>11:59 PM the Tuesday before class</b>. Late work isn't accepted,
and your four lowest grades are dropped.</p>
<p class=muted>Commentary guidelines adapted from <a href="{e(C['acknowledgement_url'])}commentary/">Penn CIS 7000</a>.
The approach tree is adapted from the research canvas used in this course.</p>"""
    return page("Representations", "representations", body)


# ---------------------------------------------------------------- calendar
def ics():
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//{C['code']}//Course//EN", "CALSCALE:GREGORIAN"]
    for s in DATA["sessions"]:
        if s.get("no_class"):
            continue
        d = s["date"].strftime("%Y%m%d")
        topics = " / ".join(t["title"] for t in s["topics"])
        lines += ["BEGIN:VEVENT", f"UID:{d}-{C['code'].replace(' ', '')}@vanderbilt.edu",
                  f"DTSTART;VALUE=DATE:{d}", f"SUMMARY:{C['code']}: {s['theme']}",
                  f"DESCRIPTION:{topics}".replace(",", "\\,"), f"LOCATION:{C['room']}", "END:VEVENT"]
    return "\r\n".join(lines + ["END:VCALENDAR"]) + "\r\n"


def css():
    return (ROOT / "static" / "style.css").read_text() \
        .replace("--primary:#1F4E9C", f"--primary:{B['primary']}") \
        .replace("--dark:#0F2A57", f"--dark:{B['dark']}") \
        .replace("--light:#E8EEF8", f"--light:{B['light']}") \
        .replace("--accent:#CFAE70", f"--accent:{B['accent']}")


if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "index.html").write_text(home())
    (OUT / "schedule.html").write_text(schedule())
    (OUT / "representations.html").write_text(representations())
    # keep old links working
    (OUT / "commentary.html").write_text('<!DOCTYPE html><meta http-equiv="refresh" content="0; url=representations.html#commentary">')
    (OUT / "calendar.ics").write_text(ics())
    (OUT / "style.css").write_text(css())
    print(f"Built {len(list(OUT.iterdir()))} files into {OUT}")
