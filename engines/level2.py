"""Level 2 (ages 10–13): guess what Emkay does, the next word, would you
click, and ad, opinion or news.

* ``predict`` – "Does Emkay understand this: *wat time is it*?" The child
  guesses, and the assistant itself is the facit: the skill asks the real
  pipeline (``probe``, set by the skill: ovos-core's intent.service.intent.get,
  which matches without running anything) and the teacher says who would
  have answered and how sure it was. Without an assistant to ask (tests,
  another OVOS that doesn't answer) the expected answer is used.
* ``next_word`` – "What is the next word: *before bed I brush my …*?" The
  child guesses like a language model does: the word that usually comes
  next.
* ``click`` – "Would you do it?" A message, a link, an app that wants
  something: yes or no, and why.
* ``source_kind`` – "Is it an ad, an opinion or news?"
"""
from typing import Callable, Optional

from ovos_teacher_core.engine import CHOICE, VOICE, Engine, Param, Problem, Step

from .statements import NO, YES

_SETS = [Param("set", "choice", "basic", choices=["basic", "more"])]


def _pool(bank, params):
    return sorted(k for k, v in bank.items() if v[1] or params["set"] == "more")


class Predict(Engine):
    """Guess what Emkay does – then Emkay itself tells."""
    id = "predict"
    voice_fit = VOICE
    grade_from, grade_to = "g3", "g7"
    params = list(_SETS)
    levels = []
    #: sentence id -> (expected answer, in the basic set, kind of sentence).
    #: The sentence is ``sentence_<id>`` in each language; its kind says why
    #: it is (or isn't) understood: ``why_predict_<kind>``.
    BANK = {
        "time_plain": (YES, True, "plain"),          # what time is it
        "time_typo": (YES, True, "typo"),            # wat time is it
        "time_other_words": (YES, False, "other_words"),  # do you know what the time is
        "time_other_lang": (NO, True, "other_lang"),  # the same in another language
        "dice_plain": (YES, True, "plain"),          # roll a die
        "dice_typo": (YES, False, "typo"),           # rol a dye
        "count_plain": (YES, False, "plain"),        # count to ten
        "nonsense": (NO, True, "nonsense"),          # blorp zorp quux
        "half": (NO, False, "half"),                 # what is
    }
    #: set by the skill: sentence id -> what the pipeline would do with it
    #: ({"understood": bool, "stage": key, "skill": words, "pct": int|None}),
    #: or None when there is nobody to ask
    probe: Optional[Callable[[str], Optional[dict]]] = None

    def make(self, params, rng):
        sid = rng.choice(_pool(self.BANK, params))
        expected, _, kind = self.BANK[sid]
        steps = []
        live = self.probe(sid) if self.probe else None
        answer = expected
        if live is not None:
            answer = YES if live.get("understood") else NO
            if live.get("understood"):
                data = {"stage": live.get("stage") or "other", "skill": live.get("skill") or "",
                        "pct": live.get("pct")}
                steps.append(Step("predict_live_yes" if data["pct"] is not None else "predict_live_yes_plain",
                                  data))
            else:
                steps.append(Step("predict_live_no"))
        steps.append(Step(f"why_predict_{kind}"))
        return Problem(question="predict", data={"sentence": sid}, answer=answer, kind=CHOICE,
                       choices=[YES, NO], display="?", steps=steps, hints=[Step("hint_predict")])


#: sentence id -> (the next word, the two that don't fit, in the basic set)
NEXT_WORDS = {
    "ice": ("strawberry", ("bicycle", "tuesday"), True),
    "brush": ("teeth", ("car", "cloud"), True),
    "rain": ("rain", ("sing", "jump"), True),
    "tail": ("tail", ("spoon", "homework"), False),
    "birthday": ("birthday", ("chair", "monday"), False),
    "moon": ("moon", ("sandwich", "shoe"), False),
}


class NextWord(Engine):
    """Guess the next word, the way a language model does."""
    id = "next_word"
    voice_fit = VOICE
    grade_from, grade_to = "g3", "g7"
    params = list(_SETS)
    levels = []

    def make(self, params, rng):
        sid = rng.choice(sorted(k for k, v in NEXT_WORDS.items() if v[2] or params["set"] == "more"))
        right, others, _ = NEXT_WORDS[sid]
        choices = [right, *others]
        rng.shuffle(choices)
        return Problem(question="next_word", data={"start": sid, "choices": choices}, answer=right, kind=CHOICE,
                       choices=choices, display="?",
                       steps=[Step("next_word_is", {"start": sid, "answer": right}), Step("next_word_how")],
                       hints=[Step("hint_next_word")])


#: situation id -> (would you do it, in the basic set)
CLICKS = {
    "won_phone": (False, True), "bank_code": (False, True), "game_free_coins": (False, True),
    "map_location": (True, True), "school_site": (True, True), "pop_up_virus": (False, True),
    "friend_link": (False, False), "torch_location": (False, False), "game_microphone": (False, False),
    "update_store": (True, False),
}


class Click(Engine):
    """Would you click? A message, a link, an app that wants something."""
    id = "click"
    voice_fit = VOICE
    grade_from, grade_to = "g3", "g7"
    params = list(_SETS)
    levels = []

    def make(self, params, rng):
        sid = rng.choice(_pool(CLICKS, params))
        yes = CLICKS[sid][0]
        return Problem(question="click", data={"situation": sid}, answer=YES if yes else NO, kind=CHOICE,
                       choices=[YES, NO], display="?", steps=[Step(f"why_click_{sid}")],
                       hints=[Step("hint_click")])


AD, OPINION, NEWS = "ad", "opinion", "news"
#: text id -> (kind, in the basic set)
KINDS = {
    "shoes_ad": (AD, True), "pizza_opinion": (OPINION, True), "bridge_news": (NEWS, True),
    "game_ad": (AD, False), "homework_opinion": (OPINION, False), "weather_news": (NEWS, True),
    "influencer_ad": (AD, False), "football_opinion": (OPINION, False),
}


class SourceKind(Engine):
    """Ad, opinion or news – and who wants something from you believing it."""
    id = "source_kind"
    voice_fit = VOICE
    grade_from, grade_to = "g3", "g7"
    params = list(_SETS)
    levels = []

    def make(self, params, rng):
        sid = rng.choice(_pool(KINDS, params))
        kind = KINDS[sid][0]
        return Problem(question="source_kind", data={"post": sid}, answer=kind, kind=CHOICE,
                       choices=[AD, OPINION, NEWS], display="?", steps=[Step(f"why_kind_{kind}")],
                       hints=[Step("hint_source_kind")])


# ---- level 3 ------------------------------------------------------------------

#: sentence id -> (the one that means the same, the two that only share words, in the basic set)
SIMILAR = {
    "lights": ("lights_same", ("lights_opposite", "lights_bright"), True),
    "rain": ("rain_same", ("rain_yesterday", "rain_birthday"), True),
    "time": ("time_same", ("time_what", "time_go"), True),
    "music": ("music_same", ("music_football", "music_loud"), False),
    "hungry": ("hungry_same", ("hungry_angry", "hungry_dog"), False),
    "dice": ("dice_same", ("dice_red", "dice_carpet"), False),
}
LETTERS = ["a", "b", "c"]


class Similar(Engine):
    """Which sentence means nearly the same? Embeddings put sentences by
    meaning, not by shared words – the way m2v in Emkay understands."""
    id = "similar"
    voice_fit = VOICE
    grade_from, grade_to = "g7", "g10"
    params = list(_SETS)
    levels = []
    #: set by the skill: (target id, [option ids]) -> how alike the
    #: assistant's own embeddings find each option, in percent, or None when
    #: there is nobody to ask (Emkay's x-ray, emkay.xray.meaning)
    measure: Optional[Callable[[str, list], Optional[list]]] = None

    def make(self, params, rng):
        sid = rng.choice(sorted(k for k, v in SIMILAR.items() if v[2] or params["set"] == "more"))
        same, others, _ = SIMILAR[sid]
        options = [same, *others]
        rng.shuffle(options)
        right = LETTERS[options.index(same)]
        data = {"target": sid, **dict(zip(LETTERS, options))}
        steps = [Step("similar_is", {"same": same})]
        pcts = self.measure(sid, options) if self.measure else None
        if pcts and len(pcts) == len(LETTERS):
            steps.append(Step("similar_live", {f"p{k}": p for k, p in zip(LETTERS, pcts)}))
            best = LETTERS[max(range(len(pcts)), key=lambda i: pcts[i])]
            if best != right:   # the model isn't perfect – and that's a lesson too
                steps.append(Step("similar_live_differs", {"answer": best}))
        steps.append(Step("similar_why"))
        return Problem(question="similar", data=data, answer=right, kind=CHOICE, choices=list(LETTERS),
                       display="?", steps=steps, hints=[Step("hint_similar")])
