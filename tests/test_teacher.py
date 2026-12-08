"""The engines, the texts and the curriculum, with teacher-core's own checks."""
from pathlib import Path

import pytest

from ovos_teacher_core import curriculum
from ovos_teacher_core.testing import check_curriculum, check_dialogs, check_engine, check_locale

from ovos_skill_ai_teacher import about, demo
from ovos_skill_ai_teacher.engines import TRACKS, all_engines

ROOT = Path(__file__).resolve().parents[1]
LANGS = sorted(p.name for p in (ROOT / "locale").iterdir() if p.is_dir())
ENGINES = all_engines()
curriculum.load(str(ROOT / "curriculum"), ENGINES)   # the levels are in the YAML, as in the skill


@pytest.mark.parametrize("engine", ENGINES, ids=lambda e: e.id)
def test_engine(engine):
    assert check_engine(engine) == []


def test_texts():
    assert check_dialogs(ENGINES, str(ROOT / "locale"), LANGS) == []
    assert check_locale(str(ROOT / "locale"), LANGS) == []


def test_curriculum():
    assert check_curriculum(str(ROOT / "curriculum"), ENGINES) == []


def test_every_track_engine_exists():
    ids = {e.id for e in ENGINES}
    assert {e for t in TRACKS.values() for e in t} == ids


@pytest.mark.parametrize("lang", LANGS)
def test_the_same_files_in_every_language(lang):
    names = {p.name for p in (ROOT / "locale" / "en-US").iterdir()}
    assert {p.name for p in (ROOT / "locale" / lang).iterdir()} == names


# ---- about itself, from the configuration ------------------------------------

def cfg(stt="ovos-stt-plugin-whisper-browser", tts="ovos-tts-plugin-piper-browser", **listener):
    return {"listener": {"wake_word": "hey_emkay", **listener}, "hotwords": {"hey_emkay": {"utterance": "hey emkay"}},
            "stt": {"module": stt}, "tts": {"module": tts}}


def keys(kind, config, local_only=None):
    return [k for k, _ in about.answer(kind, about.facts(config, local_only))]


def test_speech_on_the_device_stays_there():
    assert keys("send", cfg()) == ["about_send_stt_device", "about_send_words"]


def test_a_server_is_named():
    c = cfg(stt="ovos-stt-plugin-server")
    c["stt"]["ovos-stt-plugin-server"] = {"url": "https://stt.example.org/stt"}
    f = about.facts(c)
    assert f["stt_where"] == "server" and f["stt_host"] == "stt.example.org"
    assert keys("send", c)[0] == "about_send_stt_server"


def test_openvoiceos_servers_by_default_and_the_house():
    assert about.facts(cfg(stt="ovos-stt-plugin-server"))["stt_where"] == "public"
    c = cfg(stt="ovos-stt-plugin-server")
    c["stt"]["ovos-stt-plugin-server"] = {"url": "http://192.168.1.20:8080"}
    assert about.facts(c)["stt_where"] == "house"


def test_the_browser_and_local_only():
    assert keys("send", cfg(stt="ovos-stt-plugin-browser"))[0] == "about_send_stt_browser"
    assert keys("send", cfg(stt="ovos-stt-plugin-server"), local_only=True) == ["about_send_local_only"]


def test_listening_follows_the_settings():
    assert keys("listen", cfg()) == ["about_listen_wake", "about_listen_not_kept"]
    assert keys("listen", cfg(continuous_listen=True))[0] == "about_listen_continuous"
    assert "about_listen_hybrid" in keys("listen", cfg(hybrid_listen=True))
    room = cfg(audio_transformers={"ovos-audio-transformer-plugin-overheard-manners": {}})
    assert "about_listen_room" in keys("listen", room)
    assert keys("listen", cfg(save_utterances=True))[-1] == "about_save_yes"
    assert keys("save", cfg(record_wake_words=True)) == ["about_save_no", "about_save_wake_words"]


# ---- the live demo's words, from the x-ray ------------------------------------

def turn(heard, stages, winner=None, network=(), voice="device"):
    return {"id": heard, "final": True, "t0": 10, "heard": {"text": heard}, "stages": stages,
            "winner": winner, "network": list(network), "voice": {"place": voice}}


def test_a_sure_answer():
    t = turn("what time is it", [], {"plugin": "ovos-padatious-pipeline-plugin", "skill_id": "ovos-skill-date-time.openvoiceos", "conf": 1.0})
    said = demo.comment(t)
    assert said[1] == ("demo_won_sure", {"stage": "padatious", "skill": "date time", "pct": 100})
    assert ("demo_out_none", {}) in said and ("demo_voice_device", {}) in said


def test_nonsense_shows_the_best_guess():
    stages = [{"plugin": "ovos-padatious-pipeline-plugin", "result": "no",
               "guess": {"skill_id": "ovos-skill-alerts.openvoiceos", "conf": 0.832}},
              {"plugin": "ovos-m2v-pipeline", "result": "no", "guess": {"skill_id": "x", "conf": 0.04}}]
    t = turn("blorp zorp", stages, {"plugin": "ovos-fallback-pipeline-plugin", "skill_id": "ovos-skill-fallback-unknown.openvoiceos"},
             network=[{"service": "weather", "for_this": False}])
    said = demo.comment(t, nonsense=True)
    assert ("demo_guessed", {"stage": "padatious", "skill": "alerts", "pct": 83}) in said
    assert said[-3][0] == "demo_last_resort"
    assert ("demo_out_none", {}) in said        # the weather in the background was not this sentence


def test_which_sentences_count():
    t = turn("x", [])
    assert demo.counts(t, 5, "me")
    assert not demo.counts({**t, "final": False}, 5, "me")
    assert not demo.counts({**t, "about_xray": True}, 5, "me")
    assert not demo.counts(t, 50, "me")
    assert not demo.counts({**t, "winner": {"skill_id": "me"}}, 5, "me")
