"""The AI teacher's engines. They know no language: ids in, ids out – the
teacher's dialogs say them.

Track "how AI works": steps, listening, guessing; level 2 predict ("guess
what Emkay does"), learning, next_word.
Track "privacy and life online": share_online, secrets, strangers; level 2
click ("would you click?"), passwords, footprint.
Track "information and knowledge" (checking sources): sources; level 2
source_kind (ad, opinion or news), checking.
"""
from .level2 import Click, NextWord, Predict, SourceKind
from .privacy import Secrets, ShareOnline
from .statements import Checking, Footprint, Guessing, Learning, Listening, Passwords, Sources, Strangers
from .steps import Steps

#: the tracks: their engines in the order they are taught (level 1, then level 2)
TRACKS = {
    "ai": ["steps", "listening", "guessing", "predict", "learning", "next_word"],
    "privacy": ["share_online", "secrets", "strangers", "click", "passwords", "footprint"],
    "sources": ["sources", "source_kind", "checking"],
}


def all_engines():
    return [Steps(), Listening(), Guessing(), ShareOnline(), Secrets(), Strangers(), Sources(),
            Predict(), Learning(), NextWord(), Click(), Passwords(), Footprint(), SourceKind(), Checking()]
