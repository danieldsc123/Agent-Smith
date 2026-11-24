"""JSON contracts shared by both benchmarks."""

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


class StepMetrics(BaseModel):
    step: int
    input_tokens: int
    output_tokens: int
    request_time_ms: float
    timestamp: str = Field(default_factory=utc_timestamp)
    api_url: str = ""
    model_name: str = ""
    llm_output: str = ""
    sandbox_input: str = ""
    sandbox_output: str = ""
    retries: int = 0


class SolutionOutput(BaseModel):
    task_id: str
    benchmark: Literal["mbpp", "swebench"]
    success: bool
    solution: str
    iterations: int
    total_requests: int
    total_input_tokens: int
    total_output_tokens: int
    total_time_seconds: float
    steps: list[StepMetrics] = Field(default_factory=list)
    system_prompt: str = ""
    error: str | None = None
    timestamp: str = Field(default_factory=utc_timestamp)
