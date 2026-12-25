"""Settings of the optional local language model."""

from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config import BACKEND_DIR, ENV_FILES, PROJECT_ROOT


class LLMConfig(BaseSettings):
    """Each setting can be given in .env with the prefix LLM_, such as LLM_MODEL_FILE."""

    model_config = SettingsConfigDict(
        env_prefix="LLM_", env_file=ENV_FILES, extra="ignore", protected_namespaces=()
    )

    model_repo: str = "LiquidAI/LFM2-1.2B-RAG-GGUF"  # on huggingface.co
    model_file: str = "LFM2-1.2B-RAG-Q4_K_M.gguf"
    model_path: Path = BACKEND_DIR / "models"
    context_window: int = Field(4096, ge=1024)
    max_tokens: int = Field(400, ge=16)
    temperature: float = Field(0.0, ge=0, le=2)  # 0 keeps answers close to the sources

    @field_validator("model_path")
    @classmethod
    def from_project_root(cls, value: Path) -> Path:
        return value if value.is_absolute() else PROJECT_ROOT / value

    @property
    def file(self) -> Path:
        return self.model_path / self.model_file
