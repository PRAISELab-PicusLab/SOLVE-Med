"""
Centralised settings module.  Add new env vars here once.
"""
from pydantic_settings import BaseSettings
from pydantic import Field, validator
from loguru import logger
import os

class Settings(BaseSettings):
    hf_token: str | None        = Field(
        default_factory=lambda: os.getenv("APP_HF_TOKEN"),
        env="APP_HF_TOKEN",
    )
    azure_key: str | None       = Field(
        default_factory=lambda: os.getenv("APP_AZURE_KEY"),
        env="APP_AZURE_KEY",
    )
    azure_region: str           = Field("italynorth", env="APP_AZURE_REGION")
    azure_api_version: str      = Field("3.0", env="APP_AZURE_API_VERSION")

    load_strategy: str          = Field("low_mem", env="APP_LOAD_STRATEGY")
    default_orchestrator: str   = Field("gemma9b_4bit", env="APP_DEFAULT_ORCHESTRATOR")

    # optional forced device (cpu / cuda)
    force_device: str | None    = Field(None, env="APP_FORCE_DEVICE")

    @validator("load_strategy")
    def _ls_ok(cls, v):
        if v not in ("low_mem", "full_mem"):
            raise ValueError("load_strategy must be low_mem | full_mem")
        return v

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
logger.info("Settings loaded – strategy = {}", settings.load_strategy)
