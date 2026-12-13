"""Central configuration loaded from environment variables (.env)."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Immutable settings snapshot for the whole application."""

    llm_model: str = os.getenv("LLM_MODEL", "qwen2.5:3b-instruct")
    llm_api_key: str = os.getenv("LLM_API_KEY", "ollama")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")

    chunk_size: int = int(os.getenv("CHUNK_SIZE", "900"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "120"))
    top_k: int = int(os.getenv("TOP_K", "6"))
    max_per_doc: int = int(os.getenv("MAX_PER_DOC", "3"))
    min_score: float = float(os.getenv("MIN_SCORE", "0.35"))

    embed_model: str = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")
    chroma_dir: str = os.getenv("CHROMA_DIR", ".chroma")
    collection: str = "policy"

    raw_dir: str = os.getenv("RAW_DIR", "data/raw")
    processed_dir: str = os.getenv("PROCESSED_DIR", "data/processed")


settings = Settings()
