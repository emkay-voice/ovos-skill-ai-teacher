"""Level 4 (adults and developers): the order of OVOS' pipeline, read from the
assistant's own configuration."""
from typing import Callable, List, Optional

from ovos_teacher_core.engine import CHOICE, VOICE, Engine, Param, Problem, Step

from ..demo import stage_key

#: ovos-core's pipeline when the assistant doesn't tell its own
DEFAULT_PIPELINE = [
    "ovos-stop-pipeline-plugin-high", "ovos-converse-pipeline-plugin", "ovos-ocp-pipeline-plugin-high",
    "ovos-padatious-pipeline-plugin-high", "ovos-adapt-pipeline-plugin-high", "ovos-m2v-pipeline-high",
    "ovos-ocp-pipeline-plugin-medium", "ovos-fallback-pipeline-plugin-high", "ovos-stop-pipeline-plugin-medium",
    "ovos-adapt-pipeline-plugin-medium", "ovos-common-query-pipeline-plugin",
    "ovos-fallback-pipeline-plugin-medium", "ovos-fallback-pipeline-plugin-low",
]


def stage_order(pipeline: List[str]) -> List[str]:
    """The stages of a pipeline (by their text key), in the order each first tries."""
    order = []
    for plugin in pipeline or []:
        key = stage_key(plugin)
        if key != "other" and key not in order:
            order.append(key)
    return order


class PipelineOrder(Engine):
    """Which step tries first? The facit is the assistant's own pipeline
    (mycroft.conf, intents → pipeline): sure matchers first, guesses later,
    the last resort last."""
    id = "pipeline_order"
    voice_fit = VOICE
    grade_from, grade_to = "g10", "g10"
    params = [Param("set", "choice", "basic", choices=["basic", "more"])]
    levels = []
    #: set by the skill: the pipeline as the assistant is configured, or None
    pipeline: Optional[Callable[[], Optional[List[str]]]] = None

    def make(self, params, rng):
        order = stage_order((self.pipeline() if self.pipeline else None) or DEFAULT_PIPELINE)
        if len(order) < 2:
            order = stage_order(DEFAULT_PIPELINE)
        if params["set"] == "basic":
            # the first steps against the later ones: the clearer cases
            half = max(1, len(order) // 2)
            a, b = rng.choice(order[:half]), rng.choice(order[half:])
            if rng.random() < 0.5:
                a, b = b, a
        else:
            a, b = rng.sample(order, 2)
        first = a if order.index(a) < order.index(b) else b
        return Problem(question="pipeline_order", data={"stage_a": a, "stage_b": b},
                       answer="a" if first == a else "b", kind=CHOICE, choices=["a", "b"], display="?",
                       steps=[Step("pipeline_order_is", {"first": first, "n": order.index(first) + 1,
                                                         "total": len(order)}),
                              Step("why_pipeline_order")],
                       hints=[Step("hint_pipeline_order")])
