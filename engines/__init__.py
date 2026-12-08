"""The AI teacher's engines. They know no language: ids in, ids out – the
teacher's dialogs say them.

Track "how AI works": steps, listening, guessing; level 2 predict ("guess
what Emkay does"), learning, next_word.
Track "privacy and life online": share_online, secrets, strangers; level 2
click ("would you click?"), passwords, footprint.
Track "information and knowledge" (checking sources): sources; level 2
source_kind (ad, opinion or news), checking.

Level 3: similar (embeddings), under_the_hood, language_models; profiling,
rights; misinformation – and, on Emkay, following a skill's code live.

Level 4 (adults and developers): pipeline_order (from the assistant's own
configuration), architecture, in_the_browser, evaluation; by_design,
threat_models, family_safety; fact_checking, talking_about_it.
"""
from .level2 import Click, NextWord, Predict, Similar, SourceKind
from .level4 import PipelineOrder
from .privacy import Secrets, ShareOnline
from .statements import (Architecture, ByDesign, Checking, Evaluation, FactChecking, FamilySafety, Footprint,
                         Guessing, InTheBrowser, LanguageModels, Learning, Listening, Misinformation, Passwords,
                         Profiling, Rights, Sources, Strangers, TalkingAboutIt, ThreatModels, UnderTheHood)
from .steps import Steps

#: the tracks: their engines in the order they are taught (level 1, then level 2)
TRACKS = {
    "ai": ["steps", "listening", "guessing", "predict", "learning", "next_word",
           "similar", "under_the_hood", "language_models",
           "pipeline_order", "architecture", "in_the_browser", "evaluation"],
    "privacy": ["share_online", "secrets", "strangers", "click", "passwords", "footprint", "profiling", "rights",
                "by_design", "threat_models", "family_safety"],
    "sources": ["sources", "source_kind", "checking", "misinformation", "fact_checking", "talking_about_it"],
}


def all_engines():
    return [Steps(), Listening(), Guessing(), ShareOnline(), Secrets(), Strangers(), Sources(),
            Predict(), Learning(), NextWord(), Click(), Passwords(), Footprint(), SourceKind(), Checking(),
            Similar(), UnderTheHood(), LanguageModels(), Profiling(), Rights(), Misinformation(),
            PipelineOrder(), Architecture(), InTheBrowser(), Evaluation(), ByDesign(), ThreatModels(),
            FamilySafety(), FactChecking(), TalkingAboutIt()]
