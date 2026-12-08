"""What is private: what to tell someone online you don't know, and good and
bad secrets.

* ``share_online`` – "May you tell your address to someone online you don't
  know?" Yes for what nobody can use to find you (your favourite colour), no
  for what can (where you live, your school, a photo of you, a password).
* ``secrets`` – "Is it a good or a bad secret: …?" A good secret is fun and
  ends soon (a present); a bad one makes you worried, or someone asks you not
  to tell your grown-ups – that one you tell a grown-up you trust.
"""
from ovos_teacher_core.engine import CHOICE, VOICE, Engine, Param, Problem, Step

from .statements import NO, YES

#: id -> (fine to tell someone online you don't know, in the basic set)
ITEMS = {
    "address": (False, True), "school": (False, True), "photo": (False, True),
    "password": (False, True), "full_name": (False, False), "phone": (False, False),
    "where_now": (False, False),
    "colour": (True, True), "animal": (True, True), "game": (True, False), "drawing": (True, False),
}

#: id -> (good secret, in the basic set)
SECRETS = {
    "present": (True, True), "party": (True, True), "hide_and_seek": (True, False),
    "dont_tell_parents": (False, True), "gift_for_secret": (False, True), "worried": (False, False),
}
GOOD, BAD = "good", "bad"


class ShareOnline(Engine):
    id = "share_online"
    voice_fit = VOICE
    grade_from, grade_to = "k", "g3"
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]
    levels = []

    def make(self, params, rng):
        pool = sorted(k for k, (_, basic) in ITEMS.items() if basic or params["set"] == "more")
        item = rng.choice(pool)
        fine = ITEMS[item][0]
        return Problem(question="share_online", data={"item": item}, answer=YES if fine else NO, kind=CHOICE,
                       choices=[YES, NO], display="?",
                       steps=[Step("share_fine" if fine else "share_private", {"item": item})],
                       hints=[Step("hint_share_find")])


class Secrets(Engine):
    id = "secrets"
    voice_fit = VOICE
    grade_from, grade_to = "k", "g3"
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]
    levels = []

    def make(self, params, rng):
        pool = sorted(k for k, (_, basic) in SECRETS.items() if basic or params["set"] == "more")
        sid = rng.choice(pool)
        good = SECRETS[sid][0]
        return Problem(question="secret", data={"secret": sid}, answer=GOOD if good else BAD, kind=CHOICE,
                       choices=[GOOD, BAD], display="?",
                       steps=[Step("secret_good" if good else "secret_bad", {"secret": sid})],
                       hints=[Step("hint_secret_feel")])
