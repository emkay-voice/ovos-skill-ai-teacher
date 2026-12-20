import os
"""The skill on a fake bus: lessons, the live demo, and answers about itself."""
import pytest
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_skill_ai_teacher import AITeacherSkill


@pytest.fixture
def skill(tmp_path):
    AITeacherSkill.__del__ = lambda self: None
    bus = FakeBus()
    s = AITeacherSkill(bus=bus, skill_id="ovos-skill-ai-teacher.test")
    s.settings["learners_file"] = str(tmp_path / "learners.json")
    s.initialize()
    s.said, s.answers, s.sent = [], [], []
    s.speak = lambda text, *a, **k: s.said.append(text)
    s.say = lambda text, *a, **k: s.said.append(text)

    def get_response(dialog=None, *a, **k):
        s.said.append(dialog)
        return s.answers.pop(0) if s.answers else None
    s.get_response = get_response
    s.ask_yesno = lambda prompt, *a, **k: (s.said.append(prompt), s.answers.pop(0) if s.answers else None)[1]
    s.wait_for_answer = lambda: s.answers.pop(0) if s.answers else None
    s.gui = None
    for t in ("ovos.xray.show", "ovos.xray.hide"):
        bus.on(t, lambda m, t=t: s.sent.append((t, (Message.deserialize(m) if isinstance(m, str) else m).data)))
    yield s
    s.shutdown()


def lang(monkeypatch, value):
    monkeypatch.setattr(AITeacherSkill, "lang", property(lambda self: value))


def xray(skill):
    """An assistant with an x-ray (Emkay): ovos.xray.ping is answered."""
    def pong(m):
        m = Message.deserialize(m) if isinstance(m, str) else m
        skill.bus.emit(m.response({"available": True, "depth": 1, "screen": True}))
    skill.bus.on("ovos.xray.ping", pong)


def text(skill):
    return " ".join(t for t in skill.said if isinstance(t, str))


def test_a_danish_lesson_in_privacy(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    skill.answers = ["jeg hedder Ida", "hun er syv år"] + ["nej"] * 12
    skill.handle_track(Message("x", {}), "privacy")
    t = text(skill)
    assert "Ida" in t and "nettet" in t
    assert skill.progress.tried(skill.progress.learner(), "ai", "share_online") > 0


def test_the_track_goes_on_to_what_is_not_tried():
    from ovos_skill_ai_teacher.engines import TRACKS
    assert TRACKS["privacy"][0] == "share_online"


@pytest.mark.parametrize("said,choices,answer", [
    ("det er rigtigt", ["yes", "no"], "yes"),
    ("forkert", ["yes", "no"], "no"),
    ("en dårlig", ["good", "bad"], "bad"),
    ("ikke lyden men ordene", ["sound", "words", "answer"], "words"),
    ("at forstå", ["meaning", "answer", "sound"], "meaning"),
    ("bananer", ["yes", "no"], None),
])
def test_answers_are_heard(skill, monkeypatch, said, choices, answer):
    lang(monkeypatch, "da-DK")
    from ovos_teacher_core.engine import Problem
    p = Problem(question="q", data={}, answer=choices[0], kind="choice", choices=choices)
    assert skill.parse_answer(said, p, "da-DK") == answer


def test_without_an_xray_the_lesson_starts_at_once(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    skill.progress.add("sam", "k")
    skill.answers = ["I don't know"] * 12
    skill.handle_track(Message("x", {}), "ai")
    assert skill._demo is None and not skill.sent
    assert skill.progress.tried(skill.progress.learner(), "ai", "steps") > 0


def test_the_live_demo(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    xray(skill)
    skill.progress.add("sam", "k")
    skill.handle_track(Message("x", {}), "ai")
    assert skill.sent[0][0] == "ovos.xray.show"
    assert skill._demo["round"] == 1 and "Say something" in text(skill)
    since = skill._demo["since"]

    def child_said(heard, winner, stages=()):
        skill.bus.emit(Message("ovos.xray.turn", {
            "id": heard, "final": True, "t0": since + 1000, "heard": {"text": heard}, "stages": list(stages),
            "winner": winner, "network": [], "voice": {"place": "device"}}))

    child_said("what time is it", {"plugin": "ovos-padatious-pipeline-plugin",
                                   "skill_id": "ovos-skill-date-time.openvoiceos", "conf": 1.0})
    assert "100 percent sure, so the date time skill answered" in text(skill)
    assert skill._demo["round"] == 2 and "makes no sense" in text(skill)
    skill.answers = ["I don't know"] * 12
    since = skill._demo["since"]
    child_said("blorp zorp", {"plugin": "ovos-fallback-pipeline-plugin", "skill_id": "ovos-skill-fallback-unknown.x"},
               [{"plugin": "ovos-padatious-pipeline-plugin", "result": "no", "guess": {"skill_id": "ovos-skill-alerts.x", "conf": 0.83}}])
    t = text(skill)
    assert "Padatious guessed alerts – but was only 83 percent sure" in t
    assert "Now it's your turn" in t
    assert skill._demo is None and skill.sent[-1][0] == "ovos.xray.hide"
    assert skill.progress.tried(skill.progress.learner(), "ai", "steps") > 0


def test_the_demo_ignores_its_own_sentence(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    xray(skill)
    skill.progress.add("sam", "k")
    skill.handle_track(Message("x", {}), "ai")
    since = skill._demo["since"]
    skill.bus.emit(Message("ovos.xray.turn", {"id": "a", "final": True, "t0": since + 1, "about_xray": True,
                                               "heard": {"text": "how does emkay hear me"}, "stages": []}))
    assert skill._demo["round"] == 1


def config(monkeypatch, cfg):
    import ovos_config
    monkeypatch.setattr(ovos_config, "Configuration", lambda: cfg)


def test_do_you_always_listen(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    config(monkeypatch, {"listener": {"wake_word": "hey_emkay", "hybrid_listen": True},
                         "hotwords": {"hey_emkay": {"utterance": "hey emkay"}},
                         "stt": {"module": "ovos-stt-plugin-whisper-browser"}, "tts": {"module": "ovos-tts-plugin-piper-browser"}})
    qa = skill.answer_question("lytter du altid?")
    assert "kun efter ét ord: hey emkay" in qa["answer"] and "lytter jeg videre" in qa["answer"]
    assert qa["conf"] > 0.9 and "offer" not in qa         # no x-ray here: nothing to show


def test_do_you_send_what_i_say(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    xray(skill)
    config(monkeypatch, {"listener": {}, "stt": {"module": "ovos-stt-plugin-server",
                                                 "ovos-stt-plugin-server": {"url": "https://stt.example.org"}},
                         "tts": {"module": "ovos-tts-plugin-piper-browser"}})
    qa = skill.answer_question("do you send what I say to anyone")
    assert "sent to stt.example.org" in qa["answer"] and qa["offer"] == "offer_xray"
    skill.bus.on("ovos.local_only.status", lambda m: skill.bus.emit(
        (Message.deserialize(m) if isinstance(m, str) else m).response({"enabled": True})))
    assert "local only" in skill.answer_question("do you send what I say")["answer"]


def test_other_questions_are_left_to_others(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    assert skill.answer_question("what is the capital of France") is None


def test_shall_i_show_you(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    skill._asked = "u-42"
    skill.after_answer({"xray": True})
    assert skill.sent == [("ovos.xray.show", {"id": "u-42"})]


# ---- level 2 --------------------------------------------------------------

def pipeline(skill, answers):
    """An ovos-core that answers intent.service.intent.get: `answers` maps a
    sentence to the intent it would match (or None)."""
    asked = []

    def get(m):
        m = Message.deserialize(m) if isinstance(m, str) else m
        asked.append(m.data)
        skill.bus.emit(m.reply("intent.service.intent.reply",
                               {"intent": answers.get(m.data["utterance"]), "utterance": m.data["utterance"]}))
    skill.bus.on("intent.service.intent.get", get)
    return asked


def test_guess_what_emkay_does_asks_the_pipeline(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    asked = pipeline(skill, {"wat tim is it": {"intent_service": "ovos-padatious-pipeline-plugin-high",
                                               "skill_id": "ovos-skill-date-time.openvoiceos", "conf": 0.81}})
    live = skill.probe_sentence("time_typo")
    assert live == {"understood": True, "stage": "padatious", "skill": "date time", "pct": 81}
    assert asked[0]["utterance"] == "wat tim is it" and "converse" in asked[0]["exclude_pipeline"]
    assert skill.probe_sentence("nonsense") == {"understood": False}
    # the facit is what the pipeline said, also against what was expected
    p = skill.engines["predict"].generate("basic", next(s for s in range(200) if skill.engines["predict"]
                                                        .generate("basic", s).data["sentence"] == "time_typo"))
    assert p.answer == "yes"
    r = skill._teacher().renderer
    assert "Padatious would have understood it, 81 percent sure, and the skill date time" in r.line(
        "step_" + p.steps[0].key, p.steps[0].data)


def test_guess_what_emkay_does_without_a_pipeline(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    assert skill.probe_sentence("time_plain") is None        # nobody answers: the expected answer
    p = skill.engines["predict"].generate("basic", 1)
    assert p.answer == skill.engines["predict"].BANK[p.data["sentence"]][0]
    assert p.steps[0].key.startswith("why_predict_")


def test_the_lesson_itself_is_not_a_facit(skill, monkeypatch):
    """An older ovos-core can't leave out converse: the teacher would "understand" everything."""
    lang(monkeypatch, "en-US")
    pipeline(skill, {"what time is it": {"intent_service": "ovos-converse-pipeline-plugin",
                                         "skill_id": skill.skill_id}})
    assert skill.probe_sentence("time_plain") is None


def test_a_danish_lesson_in_guessing_what_emkay_does(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    pipeline(skill, {})
    skill.progress.add("ida", "g4")
    skill.answers = ["ja"] * 14
    from ovos_teacher_core.lesson import Lesson
    skill.run(Lesson(skill._teacher(), skill.progress.learner(), "predict"))
    t = text(skill)
    assert "Forstår Emkay den her sætning" in t and "Jeg har lige spurgt mig selv" in t


@pytest.mark.parametrize("eid,said", [("next_word", "tænderne"), ("click", "nej"), ("source_kind", "en reklame"),
                                      ("passwords", "nej"), ("checking", "ja"), ("learning", "ja"),
                                      ("footprint", "ja")])
def test_level_two_in_danish(skill, monkeypatch, eid, said):
    lang(monkeypatch, "da-DK")
    skill.progress.add("ida", "g4")
    skill.answers = [said] * 14
    from ovos_teacher_core.lesson import Lesson
    skill.run(Lesson(skill._teacher(), skill.progress.learner(), eid))
    t = text(skill)
    assert "{" not in t and skill.progress.tried(skill.progress.learner(), "ai", eid) > 0


@pytest.mark.parametrize("said,choices,answer", [
    ("en reklame", ["ad", "opinion", "news"], "ad"),
    ("det er en nyhed", ["ad", "opinion", "news"], "news"),
    ("tænderne", ["car", "teeth", "cloud"], "teeth"),
])
def test_level_two_answers_are_heard(skill, monkeypatch, said, choices, answer):
    lang(monkeypatch, "da-DK")
    from ovos_teacher_core.engine import Problem
    p = Problem(question="q", data={}, answer=choices[0], kind="choice", choices=choices)
    assert skill.parse_answer(said, p, "da-DK") == answer


def test_the_track_goes_on_to_level_two(skill):
    skill.progress.add("ida", "g4")
    learner = skill.progress.learner()
    # a 4th grader is past level 1: the track starts at level 2
    assert skill.track_engine(learner, "privacy") in ("click", "passwords", "footprint")


# ---- level 3 --------------------------------------------------------------

TRACE = {"id": "u7", "skill": "ovos-skill-date-time.openvoiceos", "more": 0,
         "steps": [{"ev": "call", "file": "__init__.py", "line": 741, "fn": "TimeSkill.handle_query_time", "depth": 1},
                   {"ev": "line", "file": "__init__.py", "line": 743, "fn": "TimeSkill.handle_query_time", "depth": 1},
                   {"ev": "call", "file": "__init__.py", "line": 224, "fn": "TimeSkill._resolve_location", "depth": 2},
                   {"ev": "return", "file": "__init__.py", "line": 225, "fn": "TimeSkill._resolve_location", "depth": 2,
                    "value": "'Copenhagen'"},
                   {"ev": "line", "file": "__init__.py", "line": 745, "fn": "TimeSkill.handle_query_time", "depth": 1}],
         "files": {"__init__.py": {"start": 1, "lines": [""] * 744 + ['        self.speak_time("time_current")']}}}


def xray3(skill, trace=TRACE):
    """An Emkay with the x-ray's depth 3: ping, record and trace are answered."""
    recorded = []

    def pong(m):
        m = Message.deserialize(m) if isinstance(m, str) else m
        skill.bus.emit(m.response({"available": True, "depth": 3, "screen": True}))

    def record(m):
        m = Message.deserialize(m) if isinstance(m, str) else m
        recorded.append(m.data.get("on"))

    def give(m):
        m = Message.deserialize(m) if isinstance(m, str) else m
        skill.bus.emit(m.response(trace))
    skill.bus.on("ovos.xray.ping", pong)
    skill.bus.on("ovos.xray.record", record)
    skill.bus.on("ovos.xray.trace", give)
    return recorded


def test_the_trace_in_words():
    from ovos_skill_ai_teacher import demo
    said = dict(demo.trace_comment(TRACE))
    assert said["code_started"] == {"skill": "date time", "fn": "handle_query_time"}
    assert said["code_steps"] == {"n": 5, "count": 2}
    assert said["code_returned"] == {"fn": "_resolve_location", "value": "'Copenhagen'"}
    assert said["code_answer_line"] == {"fn": "handle_query_time", "line": 745}
    assert demo.trace_comment({"steps": []}) == [("code_nothing", {})]


def test_the_older_ones_follow_the_code(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    recorded = xray3(skill)
    skill.progress.add("ada", "g8")
    skill.answers = ["I don't know"] * 14
    skill.handle_track(Message("x", {}), "ai")
    assert skill._demo["mode"] == "code" and recorded == [True]
    assert "follow my own code" in text(skill)
    turn = {"id": "u7", "t0": skill._demo["since"] + 1, "final": True, "recorded": True,
            "heard": {"text": "what time is it"},
            "winner": {"skill_id": "ovos-skill-date-time.openvoiceos", "plugin": "ovos-padatious-pipeline-plugin"}}
    skill.handle_xray_turn(Message("ovos.xray.turn", turn))
    t = text(skill)
    assert "Its code started in the function handle_query_time" in t
    assert "It answered you in line 745" in t and "_resolve_location worked out 'Copenhagen'" in t
    assert recorded == [True, False]                       # recording off again
    assert ("ovos.xray.show", {"id": "u7", "follow": True}) in skill.sent
    assert skill._demo is None


def test_the_younger_ones_get_the_first_demo(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    recorded = xray3(skill)
    skill.progress.add("sam", "g1")
    skill.answers = ["I don't know"] * 14
    skill.handle_track(Message("x", {}), "ai")
    assert skill._demo["mode"] if "mode" in skill._demo else True
    assert skill._demo.get("mode") != "code" and recorded == []


@pytest.mark.parametrize("eid,said", [("similar", "den første"), ("under_the_hood", "ja"), ("language_models", "nej"),
                                      ("profiling", "ja"), ("rights", "ja"), ("misinformation", "nej")])
def test_level_three_in_danish(skill, monkeypatch, eid, said):
    lang(monkeypatch, "da-DK")
    skill.progress.add("ida", "g8")
    skill.answers = [said] * 14
    from ovos_teacher_core.lesson import Lesson
    skill.run(Lesson(skill._teacher(), skill.progress.learner(), eid))
    t = text(skill)
    assert "{" not in t and skill.progress.tried(skill.progress.learner(), "ai", eid) > 0


def test_which_one_means_the_same(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    p = skill.engines["similar"].generate("basic", 3)
    r = skill._teacher().renderer
    q = r.line("q_similar", p.data)
    assert q.count(":") >= 4 and "{" not in q
    from ovos_teacher_core.engine import Problem
    assert skill.parse_answer("the second one", p, "en-US") == "b"


def m2v(skill, scores):
    """Emkay's x-ray answering ovos.xray.meaning: `scores` maps a sentence to its cosine."""
    asked = []

    def meaning(m):
        m = Message.deserialize(m) if isinstance(m, str) else m
        asked.append(m.data)
        skill.bus.emit(m.response({"available": True, "others": [
            {"sentence": o, "score": scores.get(o, 0.1)} for o in m.data["others"]]}))
    skill.bus.on("ovos.xray.meaning", meaning)
    return asked


def test_emkays_own_m2v_measures_it(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    asked = m2v(skill, {"switch the kitchen lamp off": 0.84, "turn on the light in the kitchen": 0.91,
                        "the kitchen is light and bright": 0.33})
    eng = skill.engines["similar"]
    seed = next(s for s in range(200) if eng.generate("basic", s).data["target"] == "lights")
    p = eng.generate("basic", seed)
    assert asked[-1]["sentence"] == "turn off the light in the kitchen"
    keys = [s.key for s in p.steps]
    assert keys[:2] == ["similar_is", "similar_live"] and keys[-1] == "similar_why"
    r = skill._teacher().renderer
    live = r.line("step_similar_live", p.steps[1].data)
    assert "84 percent" in live and "{" not in live
    # m2v found the opposite closest: the teacher says so
    assert keys[2] == "similar_live_differs"
    opposite = next(k for k in "abc" if p.data[k] == "lights_opposite")
    assert p.steps[2].data == {"answer": opposite}
    assert f"found {opposite.upper()} closest" in r.line("step_similar_live_differs", p.steps[2].data)
    assert p.answer == next(k for k in "abc" if p.data[k] == "lights_same")   # the meaning is still the facit


def test_without_m2v_the_lesson_goes_on(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    monkeypatch.setattr(skill.bus, "wait_for_response", lambda *a, **k: None)
    p = skill.engines["similar"].generate("basic", 1)
    assert [s.key for s in p.steps] == ["similar_is", "similar_why"]
    assert skill.measure_meaning("time", ["time_same", "time_what", "time_go"]) is None


# ---- level 4 --------------------------------------------------------------

LEVEL4 = ["pipeline_order", "architecture", "in_the_browser", "evaluation", "by_design", "threat_models",
          "family_safety", "fact_checking", "talking_about_it"]


@pytest.mark.parametrize("code", sorted(os.listdir(os.path.join(os.path.dirname(__file__), "..", "locale"))))
def test_level_four_is_said(skill, monkeypatch, code):
    lang(monkeypatch, code)
    r = skill._teacher().renderer
    for eid in LEVEL4:
        for seed in range(12):
            p = skill.engines[eid].generate("more", seed)
            for key, data in [(f"q_{p.question}", p.data)] + [("step_" + s.key, s.data) for s in p.steps]:
                text = r.line(key, data)
                assert text and "{" not in text and "_" not in text.split()[0], (eid, key, text)


def test_which_step_tries_first(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    monkeypatch.setattr(skill, "own_pipeline", lambda: ["ovos-stop-pipeline-plugin-high", "ovos-adapt-pipeline-plugin-high",
                                                       "ovos-padatious-pipeline-plugin-high",
                                                       "ovos-fallback-pipeline-plugin-low"])
    skill.engines["pipeline_order"].pipeline = skill.own_pipeline
    r = skill._teacher().renderer
    for seed in range(20):
        p = skill.engines["pipeline_order"].generate("more", seed)
        order = ["stop", "adapt", "padatious", "fallback"]
        a, b = p.data["stage_a"], p.data["stage_b"]
        assert p.answer == ("a" if order.index(a) < order.index(b) else "b")
        q = r.line("q_pipeline_order", p.data)
        said = r.line("step_" + p.steps[0].key, p.steps[0].data)
        assert "{" not in q and "{" not in said and "of the 4 steps" in said
    assert "Adapt" in r.line("q_pipeline_order", {"stage_a": "adapt", "stage_b": "fallback"})


def test_the_default_pipeline(skill, monkeypatch):
    monkeypatch.setattr(skill, "own_pipeline", lambda: None)
    skill.engines["pipeline_order"].pipeline = skill.own_pipeline
    p = skill.engines["pipeline_order"].generate("basic", 3)
    assert p.answer in ("a", "b") and p.data["stage_a"] != p.data["stage_b"]
