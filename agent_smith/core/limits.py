from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class TaskLimits:
    max_iterations: int
    max_input_tokens: int
    max_output_tokens: int
    timeout_seconds: int


MBPP_LIMITS: Final = TaskLimits(10, 6_000, 1_500, 120)
SWEBENCH_LIMITS: Final = TaskLimits(30, 300_000, 10_000, 900)
