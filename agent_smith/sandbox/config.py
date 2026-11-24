"""Configuration contract for the sandbox worker."""

from pydantic import BaseModel, Field


class SandboxConfig(BaseModel):
    authorized_imports: list[str] = Field(default_factory=list)
    allowed_directories: list[str] = Field(default_factory=list)
    max_execution_time_seconds: int = Field(default=30, gt=0)
    max_memory_mb: int = Field(default=512, gt=0)
