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
