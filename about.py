"""The assistant about itself – honestly, from how it is set up right now.

"Do you always listen?", "do you send what I say to anyone?", "do you save
what I say?", "how do you hear me?", "are you alive?": the answers are put
together from the configuration (the wake word, the listening modes, the
audio transformers listening to the room, where speech is recognised and
spoken, whether what is heard is saved) and from whether the device is local
only – never from a fixed text. :func:`facts` reads it, :func:`answer` says
which dialogs to say, with what.
"""
import ipaddress
import re
from typing import List, Optional, Tuple
from urllib.parse import urlparse

#: the questions about the assistant itself, most particular first
KINDS = ("send", "save", "listen", "how", "alive")

#: speech plugins that run on the device itself
ON_DEVICE = re.compile(r"whisper|piper|vosk|onnx|openwakeword|oww|silero|precise|kokoro|nos|roest|rost|"
                       r"fasterwhisper|citrinet|mimic|espeak|pico|sam|beepspeak|dummy|matxa|pocketsphinx|"
                       r"hotkeys|snowboy|porcupine", re.I)
#: the browser's own recognition or voices (Web Speech API)
BROWSER = re.compile(r"stt-plugin-browser$|tts-plugin-browser$|web-?speech", re.I)
#: audio transformers that listen between wake words (to the room)
ROOM = re.compile(r"overheard|autovolume|auto-volume|good-manners-audio", re.I)
#: the settings where a plugin keeps the servers it talks to
HOST_KEYS = ("url", "urls", "host", "hosts", "server", "servers", "endpoint", "api_url")


def _hosts(cfg: dict) -> List[str]:
    out = []
    for key in HOST_KEYS:
        v = (cfg or {}).get(key)
        for s in ([v] if isinstance(v, str) else v if isinstance(v, (list, tuple)) else []):
            if isinstance(s, str) and s:
                out.append(urlparse(s if "//" in s else f"//{s}").hostname or s)
    return out


def _home_host(host: str) -> bool:
    """A host on the house's own network: no dots, .local/.lan/.home, or a private address."""
    h = (host or "").lower().strip("[]")
    if "." not in h or h.endswith((".local", ".lan", ".home", ".internal", ".home.arpa")):
        return True
    try:
        return ipaddress.ip_address(h).is_private
    except ValueError:
        return False


def place(module: str, plugin_cfg: dict = None) -> Tuple[str, Optional[str]]:
    """Where a speech plugin works: ("device"|"browser"|"house"|"server"|"public"|"", host)."""
    if not module:
        return "", None
    if BROWSER.search(module):
        return "browser", None
    if ON_DEVICE.search(module):
        return "device", None
    hosts = _hosts(plugin_cfg)
    if not hosts:
        return "public", None                     # a server plugin on its own default servers
    if all(_home_host(h) for h in hosts):
        return "house", hosts[0]
    return "server", next(h for h in hosts if not _home_host(h))


def facts(config: dict, local_only: Optional[bool] = None) -> dict:
    """What the configuration says about listening, speech and saving."""
    listener = config.get("listener") or {}
    ww = listener.get("wake_word") or ""
    hot = (config.get("hotwords") or {}).get(ww) or {}
    word = hot.get("utterance") or ww.replace("_", " ").strip()
    transformers = listener.get("audio_transformers") or {}
    room = sorted(n for n, c in transformers.items()
                  if ROOM.search(n) and (c or {}).get("active", True) is not False)
    stt, tts = config.get("stt") or {}, config.get("tts") or {}
    stt_where, stt_host = place(stt.get("module"), stt.get(stt.get("module") or ""))
    tts_where, tts_host = place(tts.get("module"), tts.get(tts.get("module") or ""))
    ww_module = hot.get("module") or ""
    return {
        "wake_word": word,
        "wake_word_where": place(ww_module)[0] if ww_module else "device",
        "continuous": bool(listener.get("continuous_listen")),
        "hybrid": bool(listener.get("hybrid_listen")),
        "room": room,
        "stt": engine_name(stt.get("module"), stt.get(stt.get("module") or "")),
        "stt_where": stt_where, "stt_host": stt_host,
        "tts": engine_name(tts.get("module"), tts.get(tts.get("module") or "")),
        "tts_where": tts_where, "tts_host": tts_host,
        "saves": bool(listener.get("save_utterances")),
        "saves_wake_words": bool(listener.get("record_wake_words")),
        "local_only": local_only,
    }


#: models and engines by the names people know them by
KNOWN = (("roest", "Røst"), ("rost", "Røst"), ("whisper", "Whisper"), ("piper", "Piper"), ("vosk", "Vosk"),
         ("kokoro", "Kokoro"), ("mimic", "Mimic"), ("espeak", "eSpeak"), ("citrinet", "Citrinet"))


def engine_name(module: str, plugin_cfg: dict = None) -> str:
    """The engine by its name: the model when it says more ("Røst" in the
    Whisper plugin), else the plugin ("ovos-stt-plugin-whisper-browser" -> "Whisper")."""
    for text in (str((plugin_cfg or {}).get("model") or ""), module or ""):
        for part, name in KNOWN:
            if part in text.lower():
                return name
    name = re.sub(r"^ovos-(stt|tts|ww)-plugin-", "", module or "").replace("-", " ").replace("_", " ")
    return name.strip() or "?"


def answer(kind: str, f: dict) -> List[Tuple[str, dict]]:
    """The dialogs that answer a question of ``kind`` (KINDS), in order, with their data."""
    data = {"wake_word": f["wake_word"], "stt": f["stt"], "tts": f["tts"],
            "stt_host": f["stt_host"] or "", "tts_host": f["tts_host"] or ""}
    out = []
    if kind == "listen":
        out.append(("about_listen_continuous" if f["continuous"] else "about_listen_wake", data))
        if f["hybrid"] and not f["continuous"]:
            out.append(("about_listen_hybrid", data))
        if f["room"]:
            out.append(("about_listen_room", data))
        out.append(("about_save_yes" if f["saves"] else "about_listen_not_kept", data))
    elif kind == "send":
        if f["local_only"]:
            out.append(("about_send_local_only", data))
        else:
            out.append((f"about_send_stt_{f['stt_where'] or 'device'}", data))
            if f["tts_where"] in ("server", "public", "house"):
                out.append((f"about_send_tts_{f['tts_where']}", data))
            out.append(("about_send_words", data))
    elif kind == "save":
        out.append(("about_save_yes" if f["saves"] else "about_save_no", data))
        if f["saves_wake_words"]:
            out.append(("about_save_wake_words", data))
    elif kind == "how":
        out.append(("about_how_wake", data))
        out.append((f"about_how_stt_{f['stt_where'] or 'device'}", data))
        out.append(("about_how_meaning", data))
        out.append((f"about_how_tts_{f['tts_where'] or 'device'}", data))
    elif kind == "alive":
        out.append(("about_alive", data))
    return out
