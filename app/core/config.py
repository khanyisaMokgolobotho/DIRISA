from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DIRISA_", env_file=".env", extra="ignore")

    app_name: str = "DIRISA Backend"
    data_dir: Path = Field(default=Path("data"))
    knowledge_base_file: Path = Field(default=Path("data/knowledge_base.json"))
    chunk_size: int = 500
    chunk_overlap: int = 100
    retrieval_limit: int = 3
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3"
    wiki_start_url: str = "https://service.dirisa.ac.za/wiki#/"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.knowledge_base_file.parent.mkdir(parents=True, exist_ok=True)
    return settings
