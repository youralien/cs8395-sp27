# CS 8395-04 · Theories & Frontiers of HCI · Vanderbilt · Spring 2027

The course website and lecture-slide workflow, adapted from Penn's
[CIS 7000: HCI Foundations & Frontiers](https://www.pennhci.com/cis7000-sp26/)
(Andrew Head & Danaé Metaxa, Spring 2026) for **one 3-hour meeting per week, on Wednesdays**.

**Live site:** https://youralien.github.io/cs8395-sp27/ (rebuilds automatically on every push to `main` that touches `course.yaml` or `site/`)

```
course.yaml              ← the one file you edit: schedule, readings, policies, colors
site/build.py            → site/public/  (index, schedule, commentary guidelines, calendar.ics)
slides/rebrand.yaml      ← Penn→Vanderbilt text swaps + patterns that flag Penn-specific slides
slides/tools/            → template, per-session frame slides, audit, rebrand, assemble, Keynote script
slides/source/penn/      ← put Penn's decks here (PDF, or .pptx exported from Keynote)
slides/source/vu/        ← your own replacement slides (PDF)
slides/manifests/        ← per-session deck recipe (auto-created, then hand-edited)
slides/out/              → frames/, decks/, audit.md
```

Setup: `pip install -r requirements.txt` (plus LibreOffice if you want the tools to make PDFs from .pptx).

## Calendar (Wednesdays)

| # | Date | Theme | Topics (A / B) |
|---|------|-------|----------------|
| 1 | Jan 13 | Computing Beyond the Desktop | Welcome + Ubicomp / Input & Output |
| 2 | Jan 20 | Sensing People | Activity Sensing / Mental Health Tech |
| 3 | Jan 27 | Design I | Design Cognition / Design Process |
| 4 | Feb 3 | Design II **(Quiz 1)** | Design Tools / Content Creation |
| 5 | Feb 10 | Social Computing | Social Media / Collaboration |
| 6 | Feb 17 | Technology, Values & Society | Society / Critical Computing |
| 7 | Feb 24 | Ways of Knowing **(Quiz 2)** | Methodology / Cognitive Models |
| 8 | Mar 3 | Human-Centered AI | HCAI / Programming & Toolkits |
| 9 | Mar 10 | Seeing with Data | Visualization / Data + HCI |
| – | Mar 17 | *Spring break* | |
| 10 | Mar 24 | Designing for Everyone **(Quiz 3)** | Accessibility / ICT4D |
| 11 | Mar 31 | Accountability | AI Auditing / Tech & Policy |
| 12 | Apr 7 | Learning & Thinking | Ed Tech / Tools for Thought |
| 13 | Apr 14 | Frontiers **(Quiz 4)** | Spatial Computing / Usable Security |
| 14 | Apr 21 | Presentations & Wrap-Up | |
| – | Apr 28–May 6 | Final exam period | |

All 26 Penn lecture topics are kept. Penn's two 80-minute meetings per week become
one session with **Topic A → 15-min break → Topic B → synthesis**, regrouped so each pair shares a theme.
Commentaries are due **Tuesday 11:59 PM**. Five quizzes became four (one every ~3 sessions);
attendance allows one free miss, since one session equals Penn's two lectures.

## Reading representations (schemas)

The course teaches that **schemas and representations are how you think about research contributions**.
Students first name a paper's contribution type (Wobbrock & Kientz 2016: empirical, artifact, methodological,
theoretical, dataset, survey, opinion), then submit **one representation per reading**. Each reading in
`course.yaml` has a `schema:` tag:

| Tag | Use for | Readings |
|---|---|---|
| `approach-tree` | Novel interactive or engineering systems | Mobi (in-class example), BeWell, Tea, Wrangler, Personal Dynamic Media |
| `sphere` | Systems or AI components whose claims rest on empirical or technical evaluation ([SPHERE](https://sphere-eval.github.io/)) | Bylinskii, Jia et al., Generative Agents, Jury Learning, GenAssist, Oak Story, Reicherts et al. |
| `commentary` | Empirical, theoretical, methodological, and opinion papers | everything else |

Sequencing: in **Session 1, Topic B** we cover contribution types and build Mobi's approach tree together.
The first homework is an approach tree for BeWell. The **Session 3 synthesis** introduces SPHERE ahead of the first card (Bylinskii, Session 4).

- `schemas/mobi-approach-tree.yaml`: the worked example, condensed from the Mobi research canvas.
  The site's Representations page and the lecture slides both draw from it.
- `slides/tools/lecture_schemas.py` builds the Session 1 Topic B lecture
  (`slides/source/vu/schemas-and-representations.pptx`). Add `vu_slides:` to a topic in `course.yaml`
  to use your own deck in place of a Penn one.
- The website's **Representations** page replaces the old Commentary Guidelines page. The old URL redirects to it.

## Website

```bash
make site      # or: python site/build.py
make preview   # http://localhost:8000
```

Deployed from `youralien/cs8395-sp27` (Settings → Pages → Source: **GitHub Actions**). `.github/workflows/pages.yml` rebuilds the site whenever `course.yaml` changes.
Reading links fall back to a Google Scholar search. Add `link:` to a reading once its PDF is on Brightspace.

## Slides: from Penn deck to a Vanderbilt 3-hour deck

**Style (matches the Penn decks):** every slide is on a slate background, RGB 85/102/124 (`#55667C`).
Section dividers have a large pale-blue (`#DCEFFD`) Gill Sans Bold title, left-aligned and vertically
centered. Content slides have a large white Gill Sans Bold title and Gill Sans Light body text with no
bullets. `**phrases**` show in bold pale blue, lines starting with `> ` are indented, and diagram
shapes are gray (`#ACACB3`). All of this is set under `brand:` in `course.yaml`.

**Once:** run `make template` and open `slides/template/CS8395-template.pptx` in Keynote. It has
title, section divider, the "HCI interdisciplinarity" diamond layout, content, agenda, discussion,
break, and quiz slides. To make it your Keynote theme, choose File → Save Theme.

**Each week (about 10 minutes of hands-on work):**

1. **Collect.** Drop the two Penn decks for the session into `slides/source/penn/`, using the
   file names in `course.yaml` (for example `2-3-design-tools.pdf`).
   - *Editable source (Keynote/PowerPoint)?* Swap the text first, keeping the original layout:
     - Keynote, in place: `osascript -l JavaScript slides/tools/keynote_rebrand.js ~/copy-of-deck.key --skip-flagged`
       (run it from this folder, on a copy). Flagged slides are marked *Skipped* so you can review them in the navigator.
     - PowerPoint: `make rebrand` writes `*-vu.pptx`, and later steps prefer the `-vu` version.
   - *PDF only?* Skip ahead. The tools work at the page level.
2. **Audit.** `make audit` writes `slides/out/audit.md`, which lists every slide that mentions Penn,
   CIS 7000, Canvas, Towne, the Penn staff, Tue/Thu dates, quizzes, guests, and so on. It also creates
   `slides/manifests/session-NN.yaml`. Logistics slides and each Penn title page are dropped by
   default. Everything else that was flagged goes on a `review:` list.
3. **Decide.** In the manifest, leave each flagged page in `review` (keep it), move it to `drop`,
   or swap it with `replace: {12: "vu/my-slide.pdf#1"}`. Build replacement slides from the template
   in Keynote, export them to PDF, and save them in `slides/source/vu/`.
4. **Assemble.** `python slides/tools/assemble.py --session 4 --stamp` → `slides/out/decks/session-04-2027-02-03.pdf`:
   VU title → agenda → logistics → (quiz) → A divider → lecture A → break → B divider → lecture B →
   synthesis prompt → next week. `--stamp` marks pages still under review with a red tag.
   Run it again without `--stamp` for the final version.

The frame slides (title, agenda, logistics, break, and so on) are generated from `course.yaml`.
Change a date, reading, or quiz there, and the next `assemble` regenerates them. Each one is also
saved as an editable `.pptx` in `slides/out/frames/`.

**Known limits:** text inside images (a Penn logo PNG, a screenshot of Canvas) can't be detected,
so check `audit.md` together with a quick visual flip-through. `keynote_rebrand.js` was written
against Keynote's scripting dictionary but hasn't been run on a real deck yet, so try it on a copy first.
Penn didn't post decks for Data + HCI, Tech & Policy, Spatial Computing, and Usable Security
(guest lectures), so those halves need your own slides. `assemble` reports them as MISSING.
