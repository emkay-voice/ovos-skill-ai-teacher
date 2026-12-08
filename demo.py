"""The live demo: the teacher talks about a sentence the child just said, from
the x-ray's own account of it (``emkay.xray.turn``, emkay-voice/emkay
docs/xray.md) – what was heard, which stage understood it and how sure it
was, the best guess when nothing was sure enough, what left the house and
where the voice was made.

Pure functions: a sentence in, the dialogs to say (with their data) out.
"""
from typing import List, Optional, Tuple

#: pipeline plugins by id: their key in the texts (stage_<key>)
STAGES = (("good-manners", "manners"), ("stop", "stop"), ("converse", "converse"),
          ("ocp", "media"), ("common-play", "media"), ("padatious", "padatious"),
          ("padacioso", "padatious"), ("m2v", "m2v"), ("adapt", "adapt"),
          ("common-query", "query"), ("common_qa", "query"), ("fallback", "fallback"),
          ("persona", "persona"), ("reading", "reading"), ("assist", "assist"))


def stage_key(plugin: str) -> str:
    p = (plugin or "").lower()
    return next((key for part, key in STAGES if part in p), "other")


def skill_words(skill_id: str) -> str:
    """"ovos-skill-date-time.openvoiceos" -> "date time"."""
    name = (skill_id or "").split(".")[0]
    for prefix in ("ovos-skill-", "skill-", "ovos-"):
        if name.startswith(prefix):
            name = name[len(prefix):]
    return name.replace("-", " ").replace("_", " ").strip()


def pct(conf) -> Optional[int]:
    return round(conf * 100) if isinstance(conf, (int, float)) else None


def best_guess(turn: dict) -> Optional[dict]:
    """The surest guess of a stage that said no – what Emkay *almost* thought."""
    guesses = [s for s in turn.get("stages") or []
               if s.get("result") != "match" and isinstance((s.get("guess") or {}).get("conf"), (int, float))]
    if not guesses:
        return None
    s = max(guesses, key=lambda s: s["guess"]["conf"])
    return {"stage": stage_key(s.get("plugin")), "skill": skill_words(s["guess"].get("skill_id")),
            "pct": pct(s["guess"]["conf"])}


def comment(turn: dict, nonsense: bool = False) -> List[Tuple[str, dict]]:
    """What the teacher says about a sentence. ``nonsense``: the child was asked
    to say something that makes no sense – the guess is the point."""
    out = [("demo_heard", {"text": (turn.get("heard") or {}).get("text") or ""})]
    w = turn.get("winner")
    won_by_guess = w and stage_key(w.get("plugin")) == "fallback"
    if nonsense:
        g = best_guess(turn)
        if g and g["pct"]:
            out.append(("demo_guessed", g))
        if w and not won_by_guess:
            out.append(("demo_understood_anyway", {}))
    if w and not won_by_guess:
        data = {"stage": stage_key(w.get("plugin")), "skill": skill_words(w.get("skill_id")), "pct": pct(w.get("conf"))}
        out.append(("demo_won_sure" if data["pct"] is not None else "demo_won", data))
    elif w:
        out.append(("demo_last_resort", {"skill": skill_words(w.get("skill_id"))}))
    else:
        out.append(("demo_nobody", {}))
    sent = [e for e in turn.get("network") or [] if e.get("for_this", True)]
    if sent:
        services = sorted({e.get("service") or e.get("host") or "?" for e in sent})
        out.append(("demo_out_some", {"services": services}))
    else:
        out.append(("demo_out_none", {}))
    voice = (turn.get("voice") or {}).get("place")
    if voice:
        out.append(("demo_voice_device" if voice == "device" else "demo_voice_out", {}))
    return out


def counts(turn: dict, since: float, skill_id: str) -> bool:
    """Is this the child's sentence the demo waits for? A final one, said after
    the demo asked, not about the x-ray itself, and not answered by the teacher."""
    return bool(turn.get("final")) and not turn.get("about_xray") \
        and (turn.get("t0") or 0) >= since \
        and ((turn.get("winner") or {}).get("skill_id") != skill_id)


def predicted(intent: Optional[dict]) -> dict:
    """What the pipeline said it would do with a sentence (ovos-core's
    intent.service.intent.reply "intent", or None) – for "guess what Emkay
    does": understood or not, by which stage, which skill, how sure."""
    if not intent:
        return {"understood": False}
    conf = next((intent[k] for k in ("conf", "confidence") if isinstance(intent.get(k), (int, float))), None)
    return {"understood": True, "stage": stage_key(intent.get("intent_service")),
            "skill": skill_words(intent.get("skill_id")), "pct": pct(conf)}


# ---- following the code (level 3, the x-ray's depth 3) -----------------------

def _short(fn: str) -> str:
    """"TimeSkill.handle_query_time" -> "handle_query_time"."""
    return (fn or "").split(".")[-1]


def trace_comment(trace: Optional[dict]) -> List[Tuple[str, dict]]:
    """What the teacher says about a recording of the skill's own code
    (emkay.xray.trace, emkay-voice/emkay docs/xray.md): where it started, how
    many steps and functions, where it answered, a value it worked out."""
    steps = (trace or {}).get("steps") or []
    if not steps:
        return [("code_nothing", {})]
    files = trace.get("files") or {}
    first = next((s for s in steps if s.get("ev") == "call"), steps[0])
    out = [("code_started", {"skill": skill_words(trace.get("skill")), "fn": _short(first.get("fn"))})]
    funcs = []
    for s in steps:
        if s.get("ev") == "call" and _short(s.get("fn")) not in funcs:
            funcs.append(_short(s.get("fn")))
    out.append(("code_steps", {"n": len(steps) + (trace.get("more") or 0), "count": len(funcs)}))
    worked = next((s for s in steps if s.get("ev") == "return" and s.get("depth", 1) > 1
                   and s.get("value") not in (None, "None", "", "''")), None)
    if worked:
        out.append(("code_returned", {"fn": _short(worked.get("fn")), "value": worked.get("value")}))
    for s in steps:
        if s.get("ev") != "line":
            continue
        lines = (files.get(s.get("file")) or {}).get("lines") or []
        text = lines[s["line"] - 1] if 0 < s.get("line", 0) <= len(lines) else ""
        if "speak" in text or "play" in text:
            out.append(("code_answer_line", {"fn": _short(s.get("fn")), "line": s["line"]}))
            break
    if trace.get("more"):
        out.append(("code_more", {"n": trace["more"]}))
    return out
