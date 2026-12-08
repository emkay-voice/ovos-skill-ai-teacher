"""The AI teacher's engines. They know no language: ids in, ids out – the
teacher's dialogs say them.

Track "how AI works": steps, listening, guessing.
Track "privacy and life online": share_online, secrets, strangers.
Track "information and knowledge" (checking sources): sources.
"""
from .privacy import Secrets, ShareOnline
from .statements import Guessing, Listening, Sources, Strangers
from .steps import Steps

#: the tracks, level 1: their engines in the order they are taught
TRACKS = {
    "ai": ["steps", "listening", "guessing"],
    "privacy": ["share_online", "secrets", "strangers"],
    "sources": ["sources"],
}


def all_engines():
    return [Steps(), Listening(), Guessing(), ShareOnline(), Secrets(), Strangers(), Sources()]
