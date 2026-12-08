"""The four steps from your mouth to the answer: sound, words, meaning, answer.

* ``next``   – "Emkay has turned your voice into words. What does it do next?"
* ``before`` – "What happens just before Emkay answers?"

The choices are the steps themselves, by id; the teacher names them
(``name_step_<id>``). The worked answer says the whole row of steps.
"""
from ovos_teacher_core.engine import CHOICE, VOICE, Engine, Param, Problem, Step

STEPS = ["sound", "words", "meaning", "answer"]


class Steps(Engine):
    id = "steps"
    voice_fit = VOICE
    grade_from, grade_to = "k", "g3"
    params = [Param("mode", "choice", "next", choices=["next", "before"]),
              Param("options", "int", 3, min=2, max=4)]
    levels = []   # curriculum/levels/steps.yaml

    def make(self, params, rng):
        if params["mode"] == "next":
            i = rng.randrange(0, len(STEPS) - 1)
            right = STEPS[i + 1]
        else:
            i = rng.randrange(1, len(STEPS))
            right = STEPS[i - 1]
        given = STEPS[i]
        wrong = [s for s in STEPS if s not in (right, given)]
        rng.shuffle(wrong)
        choices = [right, *wrong[:params["options"] - 1]]
        rng.shuffle(choices)
        data = {"step": given, "choices": choices}
        p = Problem(question="steps_" + params["mode"], data=data, answer=right, kind=CHOICE,
                    choices=choices, display=" → ".join(STEPS),
                    steps=[Step("steps_row")],
                    hints=[Step("hint_steps_start"), Step("hint_steps_row")])
        for w in wrong:
            p.add_mistake(w, "steps_order")
        return p
