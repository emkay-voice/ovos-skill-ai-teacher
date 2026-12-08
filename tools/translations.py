"""Writes the texts for the languages Emkay ships besides English and Danish
(those are in locale/ by hand) from tools/translations/<lang>.py, so they can
be reviewed and corrected in one place. Machine translated and only loosely
read through – corrections from native speakers are welcome. Run from the
repository root:

    python tools/translations.py

Each language file has:
  TEXTS       {file name in locale/: text, or a list of lines (intents, vocab)}
  STATEMENTS  {question id: (question, why)} -> q_<id>.dialog, step_why_<id>.dialog
  SKILL       {"name", "description", "examples"} -> skill.json
  PANEL       {"ai.title", "ai.intro"} -> controlpanel.json (with teacher-core's shared words)
It checks that every language has every file English has, with the same {fields}.
"""
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
FIELDS = re.compile(r"{(\w+)}")


def load(lang):
    spec = importlib.util.spec_from_file_location(lang, ROOT / "tools" / "translations" / f"{lang}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def core_panel(lang):
    """teacher-core's shared control-panel words, in this language."""
    import ovos_teacher_core
    path = Path(ovos_teacher_core.__file__).parent / "locale" / lang / "controlpanel.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def fields(text):
    return set(FIELDS.findall("\n".join(text) if isinstance(text, list) else text))


def write(lang):
    m = load(lang)
    texts = dict(m.TEXTS)
    for sid, (q, why) in m.STATEMENTS.items():
        texts[f"q_{sid}.dialog"], texts[f"step_why_{sid}.dialog"] = q, why
    english = {p.name: p.read_text(encoding="utf-8") for p in (LOCALE / "en-US").iterdir()
               if p.name not in ("skill.json", "controlpanel.json")}
    missing, extra = set(english) - set(texts), set(texts) - set(english)
    assert not missing and not extra, f"{lang}: missing {sorted(missing)}, extra {sorted(extra)}"
    for name, text in texts.items():
        if name.endswith(".dialog"):
            want = {f.lower() for f in fields(english[name])}
            assert {f.lower() for f in fields(text)} == want, f"{lang}/{name}: fields {fields(text)} != {want}"
    out = LOCALE / lang
    out.mkdir(exist_ok=True)
    for name, text in texts.items():
        lines = text if isinstance(text, list) else [text]
        (out / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    skill = json.loads((LOCALE / "en-US" / "skill.json").read_text(encoding="utf-8"))
    skill.update(name=m.SKILL["name"], description=m.SKILL["description"], examples=m.SKILL["examples"])
    (out / "skill.json").write_text(json.dumps(skill, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    panel = {k: v for k, v in core_panel(lang).items() if k.startswith("teacher.")}
    panel.update(m.PANEL)
    (out / "controlpanel.json").write_text(json.dumps(panel, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return len(texts)


if __name__ == "__main__":
    for f in sorted((ROOT / "tools" / "translations").glob("*.py")):
        print(f.stem, write(f.stem))
