"""Write the teacher's guide – docs/guide/ – from the teacher itself.

    python tools/make_guide.py            # the Markdown
    python tools/make_guide.py --pdf      # and the PDF (needs Chrome or Chromium, and pip install markdown)

Every topic with its questions, the right answer and the "why" the teacher
says, the worksheets and the curriculum map are taken from the engines, the
curriculum and the English dialogs, so the guide says what the teacher really
does. The chapters told in words – what it is, how a lesson goes, the x-ray,
lesson plans, privacy – are the hand-written files in docs/guide/ (00-…, 01-…);
this script leaves those alone and writes the rest. CHROME=<path> picks the
browser for the PDF.
"""
import argparse
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from os.path import dirname, join

ROOT = dirname(dirname(os.path.abspath(__file__)))
GUIDE = join(ROOT, "docs", "guide")
LANG = "en-US"
sys.path.insert(0, dirname(ROOT))

from ovos_teacher_core import curriculum as cur                 # noqa: E402
from ovos_teacher_core.engine import CHOICE                     # noqa: E402
from ovos_teacher_core.speech import Renderer                   # noqa: E402

import ovos_skill_ai_teacher as skill                           # noqa: E402
from ovos_skill_ai_teacher.engines import TRACKS, all_engines   # noqa: E402
from ovos_skill_ai_teacher.engines.statements import YesNoEngine  # noqa: E402

LOCALE = join(ROOT, "locale")
ENGINES = all_engines()
BY_ID = {e.id: e for e in ENGINES}
CURRICULUM = cur.load(join(ROOT, "curriculum"), ENGINES)
TRACK_NAMES = {"ai": "How AI works", "privacy": "Privacy and life online", "sources": "Information and knowledge"}
#: the teacher's own way of saying a value (a stage by its name, a sentence by its words …)
_SHIM = skill.AITeacherSkill.__new__(skill.AITeacherSkill)
WORDS = Renderer(LANG, [LOCALE], say_value=lambda v, f, lang: skill.AITeacherSkill.say_value(_SHIM, v, f, lang),
                 rng=random.Random(1))
GRADES = Renderer(LANG, [join(dirname(cur.__file__), "locale")])


def line(key, data=None):
    return WORDS.line(key, data or {})


def has(key):
    return WORDS.has(key)


def grade(g):
    return GRADES.line(f"grade_{g}") if GRADES.has(f"grade_{g}") else g


def age_band(e):
    return f"{grade(e.grade_from)} to {grade(e.grade_to)}" if e.grade_from != e.grade_to else grade(e.grade_from)


def track_of(eid):
    return next(t for t, ids in TRACKS.items() if eid in ids)


def level_of(e):
    """1 to 4: where the engine sits in the plan, by the grades it is for."""
    idx = {"k": 0, "g1": 1, "g2": 2, "g3": 3, "g4": 4, "g5": 5, "g6": 6, "g7": 7, "g8": 8, "g9": 9, "g10": 10}
    if e.grade_from == "g10" and e.grade_to == "g10":
        return 4
    return 1 if idx[e.grade_from] < 3 else 2 if idx[e.grade_from] < 7 else 3


def answer_word(a):
    said = skill.AITeacherSkill.say_value(_SHIM, a, "answer", LANG) or a
    return said[:1].upper() + said[1:]


def phrase(eid):
    """What a child says to start the topic: the first line of topic_<id>.voc."""
    path = join(LOCALE, LANG, f"topic_{eid}.voc")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            first = next((l.strip() for l in f if l.strip() and not l.startswith("#")), "")
        if first:
            return first
    return eid.replace("_", " ")


def statements(e):
    """[(question, answer, why, basic)] of a yes-or-no engine."""
    out = []
    for sid, (right, basic) in sorted(e.BANK.items(), key=lambda kv: (not kv[1][1], kv[0])):
        key = f"{e.id}_{sid}"
        out.append((line(f"q_{key}"), answer_word(right), line(f"step_why_{key}"), basic))
    return out


def examples(e, n=4):
    """A few generated problems of an engine that isn't yes-or-no: question, answer, what the teacher says."""
    seen, out = set(), []
    for seed in range(60):
        p = e.generate("more" if any(lv.id == "more" for lv in e.levels) else e.levels[-1].id, seed)
        q = line(f"q_{p.question}", p.data)
        if q in seen:
            continue
        seen.add(q)
        said = [line("step_" + s.key, s.data) for s in p.steps if has("step_" + s.key)]
        out.append((q, answer_word(str(p.answer)), said))
        if len(out) == n:
            break
    return out


def topic_page(e, number):
    t = track_of(e.id)
    title = line(f"topic_{e.id}") if has(f"topic_{e.id}") else e.id.replace("_", " ")
    md = [f"# {number}. {title[:1].upper() + title[1:]}", "",
          f"*Track: {TRACK_NAMES[t]} · level {level_of(e)} · {age_band(e)} · say \"let's learn about {phrase(e.id)}\"*", ""]
    if has(f"intro_{e.id}"):
        md += [f"> {line(f'intro_{e.id}')}", ""]
    doc = (e.__doc__ or "").strip()
    if doc:
        md += [" ".join(doc.split()), ""]
    if e.levels:
        md += ["**Levels:** " + ", ".join(f"*{lv.id}* from {grade(lv.grade)}" for lv in e.levels), ""]
    if isinstance(e, YesNoEngine):
        rows = statements(e)
        md += ["## The questions", "",
               "The child answers yes or no; then the teacher explains – the *why* is the lesson. "
               "The first questions (●) come at the first level, all of them at the next.", "",
               "| | Question | Answer | What the teacher says then |", "|---|---|---|---|"]
        for q, a, why, basic in rows:
            md.append(f"| {'●' if basic else ''} | {q} | **{a}** | {why} |")
        md.append("")
    else:
        md += ["## Examples", "", "Generated by the teacher, as it says them:", ""]
        ex = examples(e)
        always = [s for s in ex[0][2] if all(s in said for _, _, said in ex)] if ex else []
        for q, a, said in ex:
            md += [f"> **Teacher:** {q}  ", f"> **Right answer:** {a}  "]
            own = [s for s in said if s not in always]
            if own:
                md += ["> **Then:** " + " ".join(own)]
            md.append("")
        if always:
            md += ["**After every answer:** " + " ".join(always), ""]
    hint = f"hint_{e.id}"
    if has(hint):
        md += [f"**Hint, when asked:** {line(hint)}", ""]
    return "\n".join(md)


def topics_index(pages):
    md = ["# The topics", "",
          "Every topic of the three tracks, in the order the teacher takes them. Each page has what the teacher "
          "says to start, the questions with their answers and what the teacher explains after each – the "
          "material for a lesson or a worksheet.", ""]
    for t, ids in TRACKS.items():
        md += [f"## {TRACK_NAMES[t]}", "", "| | Topic | Level | For |", "|---|---|---|---|"]
        for e, fname, n in pages:
            if e.id in ids:
                title = line(f"topic_{e.id}") if has(f"topic_{e.id}") else e.id
                md.append(f"| {n} | [{title}](topics/{fname}) | {level_of(e)} | {age_band(e)} |")
        md.append("")
    return "\n".join(md)


def curriculum_page():
    md = ["# The curriculum map", "",
          "What the teacher works towards, grade by grade. A *practise* goal is reached by the levels listed; a "
          "*practical* goal is something to do with Emkay itself. Level 4 is in grade 10 until ovos-teacher-core "
          "has a step for adults.", ""]
    for g in ["k", "g1", "g2", "g3", "g4", "g5", "g6", "g7", "g8", "g9", "g10"]:
        goals = CURRICULUM.goals.get(g) or []
        if not goals:
            continue
        md += [f"## {grade(g)}", "", "| Goal | How |", "|---|---|"]
        for goal in goals:
            name = line(f"goal_{goal.id}") if has(f"goal_{goal.id}") else goal.id
            if goal.activity:
                how = "Practical: " + line(goal.activity)
            else:
                how = ", ".join(f"{(line(f'topic_{p.split(chr(47))[0]}') if has(f'topic_{p.split(chr(47))[0]}') else p)}"
                                f" (*{p.split(chr(47))[1]}*)" for p in goal.practise)
            md.append(f"| {name} | {how} |")
        md.append("")
    return "\n".join(md)


def worksheets_page():
    """One worksheet per level: true or false, with room to write why, and the key at the end."""
    md = ["# Worksheets", "",
          "One sheet per level, made from the teacher's own questions: true or false – and why? The answers "
          "and the teacher's explanations are at the end of the chapter. Good after a lesson with Emkay, or as "
          "the start of a talk in class.", ""]
    keys = []
    for level in (1, 2, 3, 4):
        engs = [e for e in ENGINES if isinstance(e, YesNoEngine) and level_of(e) == level]
        if not engs:
            continue
        md += [f"## Level {level}", "", "*Name: ______________________*", ""]
        n = 0
        rows = []
        for e in engs:
            for q, a, why, basic in statements(e):
                if basic:
                    n += 1
                    md.append(f"{n}. {q}  \n   ☐ Yes ☐ No  Why? ________________________________________")
                    rows.append((n, a, why))
        md.append("")
        keys.append((level, rows))
    md += ["## The answers", ""]
    for level, rows in keys:
        md += [f"### Level {level}", ""]
        md += [f"{n}. **{a}** – {why}" for n, a, why in rows]
        md.append("")
    return "\n".join(md)


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


def build_markdown():
    shutil.rmtree(join(GUIDE, "topics"), ignore_errors=True)
    os.makedirs(join(GUIDE, "topics"), exist_ok=True)
    order = [eid for ids in TRACKS.values() for eid in ids]
    pages = []
    for n, eid in enumerate(order, 1):
        e = BY_ID[eid]
        fname = f"{n:02d}-{eid.replace('_', '-')}.md"
        write(join(GUIDE, "topics", fname), topic_page(e, n))
        pages.append((e, fname, n))
    write(join(GUIDE, "10-topics.md"), topics_index(pages))
    write(join(GUIDE, "11-curriculum-map.md"), curriculum_page())
    write(join(GUIDE, "12-worksheets.md"), worksheets_page())
    return pages


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
body { font-family: "DejaVu Sans", "Helvetica Neue", Arial, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #1b2430; }
h1 { font-size: 22pt; color: #0b5c8f; page-break-before: always; margin-top: 0; }
h1.title, h1:first-of-type { page-break-before: avoid; }
h1.title { font-size: 30pt; margin-top: 50mm; }
h2 { font-size: 14pt; color: #0b5c8f; margin-top: 18pt; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin: 6pt 0 12pt; }
th, td { border: 1px solid #d5dbe3; padding: 4pt 6pt; vertical-align: top; text-align: left; }
th { background: #eef3f8; }
blockquote { margin: 6pt 0; padding: 2pt 10pt; border-left: 3px solid #22a7f0; background: #f5f9fc; }
blockquote p { margin: 2pt 0; }
h2, h3 { page-break-after: avoid; }
blockquote, tr, li { page-break-inside: avoid; }
code { background: #eef3f8; padding: 0 3pt; border-radius: 3px; }
"""


def build_pdf(pages):
    import markdown
    chrome = os.environ.get("CHROME") or next(
        (shutil.which(c) for c in ("google-chrome", "chromium", "chromium-browser", "chrome") if shutil.which(c)), None)
    if not chrome:
        sys.exit("The PDF needs Chrome or Chromium (or CHROME=<path>).")
    order = sorted(f for f in os.listdir(GUIDE) if re.match(r"\d\d-.*\.md$", f))
    parts = []
    for f in order:
        parts.append(join(GUIDE, f))
        if f == "10-topics.md":
            parts += [join(GUIDE, "topics", fname) for _, fname, _ in pages]
    body = []
    for path in parts:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        text = re.sub(r"\]\((topics/)?[^)]+\.md\)", "]()", text)
        text = text.replace(" {.title}", "")
        body.append(markdown.markdown(text, extensions=["tables"]))
    html = ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>Emkay's AI Teacher – a guide for teachers "
            f"and parents</title><style>{CSS}</style></head><body>" + "\n".join(body) + "</body></html>")
    html = html.replace("<h1>Emkay's AI Teacher</h1>", "<h1 class='title'>Emkay's AI Teacher</h1>", 1)
    tmp = tempfile.mkdtemp()
    page = join(tmp, "guide.html")
    with open(page, "w", encoding="utf-8") as fh:
        fh.write(html)
    out = join(GUIDE, "emkay-ai-teacher-guide.pdf")
    subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={tmp}/profile", f"--print-to-pdf={out}", "file://" + page], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write the PDF (needs Chrome or Chromium, and markdown)")
    args = ap.parse_args()
    pages = build_markdown()
    print("wrote", GUIDE)
    if args.pdf:
        build_pdf(pages)
