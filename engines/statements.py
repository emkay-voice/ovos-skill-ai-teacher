"""Yes-or-no questions about how the assistant works, and who is on the other
side online.

Each engine has a bank of questions, by id, with the right answer. The teacher
asks ``q_<engine>_<id>`` and explains with ``step_why_<engine>_<id>`` – the
"why" is the lesson, more than the yes or the no. A level is the part of the
bank it asks from: ``basic`` for the youngest, ``more`` adds the rest.
"""
from ovos_teacher_core.engine import CHOICE, VOICE, Engine, Param, Problem, Step

YES, NO = "yes", "no"


class YesNoEngine(Engine):
    voice_fit = VOICE
    grade_from, grade_to = "k", "g3"
    #: id -> (right answer, in the basic set)
    BANK = {}

    params = [Param("set", "choice", "basic", choices=["basic", "more"])]
    levels = []   # curriculum/levels/<engine>.yaml

    def make(self, params, rng):
        pool = [k for k, (_, basic) in self.BANK.items() if basic or params["set"] == "more"]
        sid = rng.choice(sorted(pool))
        right = self.BANK[sid][0]
        key = f"{self.id}_{sid}"
        return Problem(question=key, data={}, answer=right, kind=CHOICE, choices=[YES, NO],
                       display="?", steps=[Step("why_" + key)])


class Listening(YesNoEngine):
    """The wake word, and that the voice becomes words before it is understood."""
    id = "listening"
    BANK = {
        "wake_word": (YES, True),       # it listens for one word all the time
        "after_word": (YES, True),      # after the wake word it hears what you say
        "saves_all": (NO, True),        # it records and keeps everything said
        "needs_word": (YES, True),      # you say the wake word before a question
        "voice_to_words": (YES, False),  # the voice becomes words before it is understood
        "other_house": (NO, False),     # it hears you from another house
    }


class Guessing(YesNoEngine):
    """The assistant guesses; it is not alive and can be wrong."""
    id = "guessing"
    BANK = {
        "alive": (NO, True),
        "guesses": (YES, True),
        "always_right": (NO, True),
        "knows_like_you": (NO, False),
        "mumble": (YES, False),          # it can misunderstand when you mumble
        "feelings": (NO, False),         # it is sad when you shout at it
    }


class Sources(YesNoEngine):
    """Checking where something comes from before you believe it or pass it on."""
    id = "sources"
    BANK = {
        "all_true": (NO, True),          # everything on the internet is true
        "many_shared": (NO, True),       # something is true because many have shared it
        "who_wrote": (YES, True),        # check who wrote it before you share it
        "ask_adult": (YES, True),        # ask a grown-up when you're not sure
        "share_first": (NO, False),      # pass it on before you've checked it
        "fake_pictures": (YES, False),   # pictures and videos can be changed or made by a computer
        "headline": (NO, False),         # the whole story is in the headline
        "assistant_wrong": (YES, False),  # an assistant like Emkay can be wrong too
    }


class Strangers(YesNoEngine):
    """Who is on the other side online."""
    id = "strangers"
    BANK = {
        "always_know": (NO, True),       # you always know who you write with in a game
        "adult_as_child": (YES, True),   # a grown-up can pretend to be a child
        "tell_adult": (YES, True),       # tell a grown-up when something online feels wrong
        "nice_is_friend": (NO, False),   # someone nice in a game is always a real friend
        "meet_alone": (NO, False),       # meet someone from the internet without a grown-up knowing
        "send_photo": (NO, False),       # send a photo of yourself to someone you don't know
    }


# ---- level 2 (ages 10–13) ---------------------------------------------------

class Learning(YesNoEngine):
    """How a machine learns: from examples, how sure it is, data from people,
    the next word."""
    id = "learning"
    grade_from, grade_to = "g3", "g7"
    BANK = {
        "examples": (YES, True),          # it learns from examples, not a rule for every sentence
        "new_sentence": (YES, True),      # it can understand a sentence it never heard
        "surest_wins": (YES, True),       # the surest skill answers
        "sure_is_right": (NO, True),      # very sure means always right
        "data_from_people": (YES, True),  # the examples come from people
        "data_dialect": (YES, False),     # worse at a dialect or a child's voice it heard little of
        "next_word": (YES, False),        # a language model guesses the next word, again and again
        "understands_like_you": (NO, False),  # a language model understands like you do
        "saves_all": (NO, False),         # Emkay saves everything you ever said
    }


class Passwords(YesNoEngine):
    """Good passwords, and who may know them."""
    id = "passwords"
    grade_from, grade_to = "g3", "g7"
    BANK = {
        "long_sentence": (YES, True),     # a long sentence beats a short word
        "same_everywhere": (NO, True),    # the same password everywhere
        "best_friend": (NO, True),        # tell it to your best friend
        "name_birthday": (NO, True),      # your name and birthday as a password
        "two_step": (YES, False),         # two-step login makes it harder for others
        "grown_up_ok": (YES, False),      # a grown-up at home who looks after you may know them
    }


class Footprint(YesNoEngine):
    """What you leave behind online, free apps and what they want."""
    id = "footprint"
    grade_from, grade_to = "g3", "g7"
    BANK = {
        "stays": (YES, True),             # what you post can stay, even if you delete it
        "others_photo": (NO, True),       # post a photo of a friend without asking
        "free_app": (YES, True),          # a free app can earn money on ads and on what it learns about you
        "private_group": (NO, True),      # a closed group is always only seen by the group
        "permissions_read": (YES, False),  # look at what an app wants before you say yes
        "cookies": (YES, False),          # websites remember what you looked at
    }


class Checking(YesNoEngine):
    """Finding the source, comparing, and who gains from it."""
    id = "checking"
    grade_from, grade_to = "g3", "g7"
    BANK = {
        "screenshot": (NO, True),         # a screenshot is proof someone said it
        "first_said": (YES, True),        # find out who said it first, and when
        "compare": (YES, True),           # other, independent sources say the same: a good sign
        "emkay_wiki": (YES, True),        # Emkay's answer from Wikipedia can be looked up and checked
        "old_news": (YES, False),         # an old story shared as if it happened today
        "who_gains": (YES, False),        # ask who gains from you believing it
        "one_site": (NO, False),          # true because the website looks professional
        "angry": (YES, False),            # what makes you angry is shared more and checked less
    }


# ---- level 3 (ages 13–16) ---------------------------------------------------

class UnderTheHood(YesNoEngine):
    """Embeddings, a small neural network, speech in and out, model size – and
    following the code."""
    id = "under_the_hood"
    grade_from, grade_to = "g7", "g10"
    BANK = {
        "emb_points": (YES, True),       # a sentence becomes numbers; the same meaning lands close
        "emb_words": (NO, True),         # two sentences must share words to land close
        "padatious_net": (YES, True),    # padatious is a small neural network taught by examples
        "spectrogram": (YES, True),      # speech recognition first turns sound into a picture of frequencies
        "code_follow": (YES, True),      # you can follow a skill's code line by line while it answers
        "overfit": (YES, False),         # learnt by heart from too few examples: fails a little different sentence
        "phonemes": (YES, False),        # a voice turns text into speech sounds before it makes sound
        "bigger_better": (NO, False),    # a bigger model is always better on a small device
    }


class LanguageModels(YesNoEngine):
    """Tokens, probabilities, temperature, the context window – and making things up."""
    id = "language_models"
    grade_from, grade_to = "g7", "g10"
    BANK = {
        "tokens": (YES, True),           # it reads text in tokens, often bits of words
        "probabilities": (YES, True),    # every possible next token gets a probability
        "hallucinate": (YES, True),      # it can make up a source that doesn't exist, and sound sure
        "sure_true": (NO, True),         # an answer that sounds very sure is always true
        "knows_today": (NO, True),       # it always knows what happened today
        "temperature": (YES, False),     # temperature makes it more surprising or more predictable
        "context": (NO, False),          # it remembers everything you ever wrote to it
        "constrained": (YES, False),     # it can be forced to answer only in a certain format
    }


class Profiling(YesNoEngine):
    """Tracking, feeds and filter bubbles, and staying safe."""
    id = "profiling"
    grade_from, grade_to = "g7", "g10"
    BANK = {
        "tracking": (YES, True),         # companies can follow you across many websites
        "feed_choice": (YES, True),      # an algorithm chooses much of what you see in a feed
        "filter_bubble": (YES, True),    # you can end up seeing mostly what you already agree with
        "profile_ads": (YES, True),      # what you like and watch builds a profile for ads
        "incognito": (NO, True),         # private browsing makes you invisible on the internet
        "local_only_free": (NO, False),  # "only local" has no drawbacks
        "public_wifi": (YES, False),     # be careful on open public wi-fi
        "updates": (YES, False),         # updates often close security holes
    }


class Rights(YesNoEngine):
    """Your rights over your data (GDPR in broad strokes), and other people's pictures."""
    id = "rights"
    grade_from, grade_to = "g7", "g10"
    BANK = {
        "access": (YES, True),           # you may ask a company which data it has about you
        "forgotten": (YES, True),        # you can sometimes have data about you deleted
        "consent": (YES, True),          # a company needs your consent or another good reason
        "share_others": (NO, True),      # share an embarrassing video of someone without asking
        "under_age": (YES, False),       # under a certain age, some apps need a parent's consent
        "terms_read": (NO, False),       # "I agree" without reading is always harmless
        "delete_everywhere": (NO, False),  # deleting your account removes everything everywhere
    }


class Misinformation(YesNoEngine):
    """How false stories spread, deepfakes and AI-made text, and how to check."""
    id = "misinformation"
    grade_from, grade_to = "g7", "g10"
    BANK = {
        "spreads_fast": (YES, True),     # false news often spreads faster than true news
        "emotion": (YES, True),          # posts are sometimes made to make you angry or scared on purpose
        "deepfake_voice": (YES, True),   # a computer can copy a voice from a short recording
        "deepfake_tell": (NO, True),     # you can always see that a video is a deepfake
        "ai_text": (YES, True),          # a language model can write a made-up article that sounds real
        "bots": (YES, False),            # many accounts sharing the same thing can be bots
        "reverse_search": (YES, False),  # search with a picture to find where it first appeared
        "lateral": (YES, False),         # leave the site and see what others say about the source
        "hallucinated_source": (NO, False),  # a source is real because an AI gave you its title
    }
