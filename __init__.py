"""AI Teacher: artificial intelligence, privacy and checking sources – with the
assistant itself as the textbook.

Built on ovos-teacher-core, which does the teaching – the lesson (I show you,
we do one together, you practise), quick practice, the quiz, levels, reviews
and learners. This skill brings the subject: the engines, the words, and two
things only an assistant can do about itself:

* **Following the code** (from 7th grade, on an x-ray of depth 3): the
  teacher turns recording on (``ovos.xray.record``), the child asks
  something, and the teacher talks about what the skill's own code did –
  where it started, how many steps, where it answered – then opens the
  recording in the x-ray's player (``ovos.xray.show`` with ``follow``).
* **The live demo** ("how does Emkay hear me?"): on an assistant with an
  x-ray on a screen (Emkay, ovos-xray's ``ovos.xray.*``) the teacher opens it, asks the child to say
  something – then something that makes no sense – and talks about what the
  x-ray saw: what was heard, which stage understood it and how sure it was,
  the best guess, what left the house. The child's sentences go through the
  real pipeline, not through the teacher. Then the lesson.
* **Honest answers about itself** ("do you always listen?", "do you send
  what I say to anyone?"), from how it is set up right now (about.py) – asked
  of the whole assistant through OVOS' common query, with "shall I show you?"
  afterwards where there is an x-ray.
"""
import time
from os.path import dirname, join

from ovos_bus_client.message import Message
from ovos_teacher_core.lesson import Lesson
from ovos_teacher_core.skill import TeacherSkill
from ovos_teacher_core.speech import Renderer
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements

from . import about, demo
from .engines import TRACKS, all_engines

XRAY_PING = "ovos.xray.ping"
XRAY_SHOW = "ovos.xray.show"
XRAY_HIDE = "ovos.xray.hide"
XRAY_TURN = "ovos.xray.turn"
XRAY_RECORD = "ovos.xray.record"
XRAY_TRACE = "ovos.xray.trace"
XRAY_MEANING = "ovos.xray.meaning"
#: from this grade on, "how does Emkay hear me?" follows the code (the x-ray's depth 3)
FOLLOW_FROM = "g7"
#: values said by name: <field> -> name_<field>_<value>.dialog
NAMED = ("step", "item", "secret", "stage", "situation", "post")
#: values that are a pipeline stage too (pipeline_order): <field> -> name_stage_<value>.dialog
STAGE_FIELDS = ("stage_a", "stage_b", "first")
#: values that are whole sentences of their own: <field> -> <field>_<value>.dialog
SENTENCES = ("sentence", "start")
#: the sentences of "which one means the same?" (similar): <field> -> sim_<value>.dialog
SIMILAR_FIELDS = ("target", "a", "b", "c", "same")
#: what a choice or an answer is called: the first of these that exists
CHOICE_NAMES = ("name_step_{}", "name_word_{}", "name_answer_{}")
#: the stages "guess what Emkay does" leaves out when it asks the pipeline:
#: the teacher's own conversation, stop, and the stages that would search the
#: web or answer anything (common query, fallback, persona)
PREDICT_SKIP = ["converse", "stop", "common_query", "common-query", "fallback", "persona"]
#: how long an answer from the pipeline is kept (seconds)
PREDICT_KEEP = 600
#: how long the demo waits for the child to say something (seconds)
DEMO_WAIT = 90


class AITeacherSkill(TeacherSkill):
    teacher_id = "ai"

    @classproperty
    def runtime_requirements(self):
        # everything happens on the device: no network needed at any time
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    @property
    def curriculum_dir(self):
        return join(dirname(__file__), "curriculum")

    @property
    def locale_root(self):
        return join(dirname(__file__), "locale")

    def make_engines(self):
        return all_engines()

    def initialize(self):
        super().initialize()
        self._demo = None          # the live demo going on: {"round", "since", "learner", "track", "seen"}
        self._probed = {}          # (lang, sentence id) -> (time, what the pipeline would do)
        if "predict" in self.engines:
            self.engines["predict"].probe = self.probe_sentence
        if "similar" in self.engines:
            self.engines["similar"].measure = self.measure_meaning
        if "pipeline_order" in self.engines:
            self.engines["pipeline_order"].pipeline = self.own_pipeline
        for track in TRACKS:
            self.register_intent_file(f"track_{track}.intent", lambda m, t=track: self.handle_track(m, t))
        self.add_event(XRAY_TURN, self.handle_xray_turn)

    # ---- how values are said -------------------------------------------------
    def _words(self, lang) -> Renderer:
        if not hasattr(self, "_renderers"):
            self._renderers = {}
        if lang not in self._renderers:
            self._renderers[lang] = Renderer(lang, [self.locale_root])
        return self._renderers[lang]

    def _choice_name(self, words, value):
        for key in CHOICE_NAMES:
            if words.has(key.format(value)):
                return words.line(key.format(value))
        return None

    def say_value(self, value, field, lang):
        words = self._words(lang)
        if field == "choices" and isinstance(value, list):
            names = [self._choice_name(words, v) or str(v) for v in value]
            return names[0] if len(names) < 2 else f'{", ".join(names[:-1])} {words.line("word_or")} {names[-1]}'
        if field == "services" and isinstance(value, list):
            return words.join(value)
        if field in STAGE_FIELDS and isinstance(value, str) and words.has(f"name_stage_{value}"):
            return words.line(f"name_stage_{value}")
        if field in NAMED and isinstance(value, str) and words.has(f"name_{field}_{value}"):
            return words.line(f"name_{field}_{value}")
        if field in SENTENCES and isinstance(value, str) and words.has(f"{field}_{value}"):
            return words.line(f"{field}_{value}")
        if field in SIMILAR_FIELDS and isinstance(value, str) and words.has(f"sim_{value}"):
            return words.line(f"sim_{value}")
        if field == "answer" and isinstance(value, str):
            # yes / no / good / bad, a step or a word by its name
            return self._choice_name(words, value)
        return None

    def parse_answer(self, utterance, problem, lang):
        """Yes and no (also "true", "wrong"), good and bad, or a step by its name."""
        if problem is None:
            return super().parse_answer(utterance, problem, lang)
        said = f" {(utterance or '').lower().strip(' .!?')} "
        found = []
        for choice in problem.choices or []:
            for phrase in self.voc_list(f"choice_{choice}") or []:
                at = said.rfind(f" {phrase.lower()} ")
                if at >= 0:
                    found.append((at, choice))
        if found:
            return max(found)[1]          # the last one said: "not sound but words"
        return None

    # ---- the tracks: "how does Emkay hear me?", "what is private?" ----------
    def track_engine(self, learner, track) -> str:
        """The engine in a track to do now: the first not tried yet in order,
        else the one tried least – among those that fit the learner's grade."""
        from ovos_teacher_core.grades import in_band
        eids = [e for e in TRACKS[track] if in_band(learner["grade"], self.engines[e].grade_from,
                                                     self.engines[e].grade_to)] or TRACKS[track]
        return min(eids, key=lambda e: (self.progress.tried(learner, self.teacher_id, e), eids.index(e)))

    def handle_track(self, message, track):
        learner = self._learner()
        if not learner:
            return
        eid = self.track_engine(learner, track)
        depth = self.xray_depth(message) if track == "ai" else 0
        if depth >= 3 and self._older(learner):
            self.start_code_demo(message, learner, eid)
            return
        if depth:
            self.start_demo(message, learner, eid)
            return
        self.run(Lesson(self._teacher(), learner, eid))

    @staticmethod
    def _older(learner) -> bool:
        from ovos_teacher_core.grades import grade_index
        try:
            return grade_index(learner["grade"]) >= grade_index(FOLLOW_FROM)
        except (KeyError, ValueError):
            return False

    # ---- the live demo -------------------------------------------------------
    def xray_depth(self, message=None) -> int:
        """How deep this assistant's x-ray goes (ovos-xray: 1 the steps, 2 the
        code, 3 following the code), 0 without one shown on a screen – nobody
        answers without ovos-xray, and without a screen there is nothing to see."""
        ping = message.forward(XRAY_PING) if message is not None else Message(XRAY_PING)
        reply = self.bus.wait_for_response(ping, XRAY_PING + ".response", timeout=1)
        if not (reply and reply.data.get("available") and reply.data.get("screen")):
            return 0
        return int(reply.data.get("depth") or 1)

    def has_xray(self, message=None) -> bool:
        return self.xray_depth(message) > 0

    def start_demo(self, message, learner, eid):
        """Explain the four steps, open the x-ray and ask the child to say
        something. The sentence goes through the real pipeline; the x-ray's
        account of it comes back as ovos.xray.turn (handle_xray_turn)."""
        self._say("demo_intro")
        self.bus.emit(message.forward(XRAY_SHOW))
        self._demo = {"round": 1, "since": time.time() * 1000, "learner": learner, "engine": eid, "seen": set()}
        self.schedule_event(self._demo_timeout, DEMO_WAIT, name="ai_teacher_demo")
        self.say(self._teacher().renderer.line("demo_ask"), expect_response=True)

    def start_code_demo(self, message, learner, eid):
        """For the older ones: follow the code. Recording on (ovos.xray.record),
        the child asks something, and the teacher talks about the skill's own
        lines – then opens the recording in the x-ray's player."""
        self._say("code_intro")
        self.bus.emit(message.forward(XRAY_RECORD, {"on": True}))
        self._demo = {"mode": "code", "round": 1, "since": time.time() * 1000, "learner": learner, "engine": eid,
                      "seen": set()}
        self.schedule_event(self._demo_timeout, DEMO_WAIT, name="ai_teacher_demo")
        self.say(self._teacher().renderer.line("code_ask"), expect_response=True)

    def _demo_timeout(self, _message=None):
        if self._demo is not None:
            if self._demo.get("mode") == "code":
                self.bus.emit(Message(XRAY_RECORD, {"on": False}))
            self._demo = None
            self._say("demo_nothing")

    def _code_turn(self, message, d, turn):
        """The child's sentence was answered and recorded: what the skill's code did."""
        self._demo = None
        self.cancel_scheduled_event("ai_teacher_demo")
        reply = self.bus.wait_for_response(message.forward(XRAY_TRACE, {"id": turn.get("id")}),
                                           XRAY_TRACE + ".response", timeout=2)
        self.bus.emit(message.forward(XRAY_RECORD, {"on": False}))
        r = self._teacher().renderer
        self.say(r.line("demo_heard", {"text": (turn.get("heard") or {}).get("text") or ""}))
        for key, data in demo.trace_comment(reply.data if reply else None):
            self.say(r.line(key, data))
        if reply and (reply.data or {}).get("steps"):
            self.bus.emit(message.forward(XRAY_SHOW, {"id": turn.get("id"), "follow": True}))
            self._say("code_follow")
        self.run(Lesson(self._teacher(), d["learner"], d["engine"]))

    def handle_xray_turn(self, message):
        d = self._demo
        turn = message.data or {}
        if d is None or turn.get("id") in d["seen"] or not demo.counts(turn, d["since"], self.skill_id):
            return
        d["seen"].add(turn.get("id"))
        if d.get("mode") == "code":
            self._code_turn(message, d, turn)
            return
        self.cancel_scheduled_event("ai_teacher_demo")
        r = self._teacher().renderer
        for key, data in demo.comment(turn, nonsense=d["round"] == 2):
            self.say(r.line(key, data))
        if d["round"] == 1:
            d["round"], d["since"] = 2, time.time() * 1000
            self.schedule_event(self._demo_timeout, DEMO_WAIT, name="ai_teacher_demo")
            self.say(r.line("demo_ask_nonsense"), expect_response=True)
            return
        self._demo = None
        self._say("demo_end")
        self.bus.emit(message.forward(XRAY_HIDE))
        self.run(Lesson(self._teacher(), d["learner"], d["engine"]))

    # ---- "guess what Emkay does": the pipeline is the facit -----------------
    def probe_sentence(self, sid):
        """What the assistant would do with sentence `sid` (in the learner's
        language) – asked of the real pipeline, which matches without running
        anything (ovos-core, intent.service.intent.get). None when nobody
        answers: then the engine uses what it expects."""
        key = (self.lang, sid)
        kept = self._probed.get(key)
        if kept and time.time() - kept[0] < PREDICT_KEEP:
            return kept[1]
        words = self._words(self.lang)
        if not words.has(f"sentence_{sid}"):
            return None
        text = words.line(f"sentence_{sid}")
        reply = self.bus.wait_for_response(
            Message("intent.service.intent.get", {"utterance": text, "lang": self.lang,
                                                  "exclude_pipeline": PREDICT_SKIP}),
            "intent.service.intent.reply", timeout=3)
        intent = (reply.data or {}).get("intent") if reply else None
        if reply is None or (intent or {}).get("skill_id") == self.skill_id:
            # nobody answered – or an older ovos-core that can't leave out
            # converse, so the lesson itself "understood" it: not a facit
            return None
        out = demo.predicted(intent)
        self._probed[key] = (time.time(), out)
        return out

    def measure_meaning(self, target, options):
        """How alike the assistant's own embeddings find each option to the
        target sentence, in percent (Emkay's m2v, ovos.xray.meaning). None
        when nobody answers: then the lesson goes on without the measurement."""
        key = (self.lang, target, tuple(options))
        kept = self._probed.get(key)
        if kept and time.time() - kept[0] < PREDICT_KEEP:
            return kept[1]
        if time.time() - self._probed.get("no_meaning", 0) < PREDICT_KEEP:
            return None   # nobody answered a moment ago: don't make every question wait
        words = self._words(self.lang)
        names = [f"sim_{s}" for s in (target, *options)]
        if not all(words.has(n) for n in names):
            return None
        texts = [words.line(n) for n in names]
        reply = self.bus.wait_for_response(
            Message(XRAY_MEANING, {"sentence": texts[0], "others": texts[1:], "lang": self.lang}),
            XRAY_MEANING + ".response", timeout=3)
        found = (reply.data or {}).get("others") if reply and (reply.data or {}).get("available") else None
        if not found or len(found) != len(options):
            self._probed["no_meaning"] = time.time()
            return None
        out = [max(0, round(float(o.get("score") or 0) * 100)) for o in found]
        self._probed[key] = (time.time(), out)
        return out

    def own_pipeline(self):
        """The pipeline this assistant is configured with (mycroft.conf,
        intents → pipeline) – the facit of "which step tries first?"."""
        try:
            return list((self.config_core.get("intents") or {}).get("pipeline") or []) or None
        except Exception:
            return None

    # ---- questions about the assistant itself (common query) -----------------
    def local_only(self):
        """Is the device local only right now? (ovos.local_only.status – the
        PHAL plugin of a device that can; None where nobody answers)."""
        reply = self.bus.wait_for_response(Message("ovos.local_only.status"), "ovos.local_only.status.response",
                                           timeout=1)
        return bool(reply.data.get("enabled")) if reply else None

    def about_kind(self, utterance: str):
        said = f" {(utterance or '').lower().strip(' .!?')} "
        for kind in about.KINDS:
            if any(f" {p.lower()} " in said for p in self.voc_list(f"about_{kind}") or []):
                return kind
        return None

    def answer_question(self, utterance):
        kind = self.about_kind(utterance)
        if not kind:
            return None
        from ovos_config import Configuration
        facts = about.facts(Configuration(), self.local_only() if kind == "send" else None)
        r = self._teacher().renderer
        answer = " ".join(r.line(key, data) for key, data in about.answer(kind, facts))
        out = {"answer": answer, "conf": 0.95, "kind": "about"}
        if kind in ("listen", "send", "how") and self.has_xray():
            out.update(offer="offer_xray", offer_data={}, xray=True)
        return out

    def handle_question_action(self, message):
        # the question's own sentence, for the x-ray: by the time "yes" is
        # said to the offer, "yes" is the newest sentence
        if message.data.get("skill_id") == self.skill_id:
            self._asked = (message.context or {}).get("utterance_id")
        super().handle_question_action(message)

    def after_answer(self, data):
        if data.get("xray"):
            asked = getattr(self, "_asked", None)
            self.bus.emit(Message(XRAY_SHOW, {"id": asked} if asked else {}))
            self._say("xray_shown")
            return
        super().after_answer(data)

    def stop(self):
        if self._demo is not None:
            if self._demo.get("mode") == "code":
                self.bus.emit(Message(XRAY_RECORD, {"on": False}))
            self._demo = None
            self.cancel_scheduled_event("ai_teacher_demo")
        return super().stop()
