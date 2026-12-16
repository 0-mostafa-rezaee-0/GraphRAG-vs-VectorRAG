"""Runtime settings, read from environment variables (see .env.example)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


@dataclass(frozen=True)
class Settings:
    corpus_dir: Path = field(default_factory=lambda: Path(_env("RC_CORPUS_DIR", str(REPO_ROOT / "data" / "corpus"))))
    questions_path: Path = field(
        default_factory=lambda: Path(_env("RC_QUESTIONS_PATH", str(REPO_ROOT / "eval" / "questions.jsonl")))
    )
    results_path: Path = field(
        default_factory=lambda: Path(_env("RC_RESULTS_PATH", str(REPO_ROOT / "eval" / "results" / "latest.json")))
    )
    # Vector RAG: how many chunks go into the context
    vector_k: int = field(default_factory=lambda: int(_env("RC_VECTOR_K", "3")))
    # Graph RAG: how far to walk from the entities named in the question, and how many facts to keep
    max_hops: int = field(default_factory=lambda: int(_env("RC_MAX_HOPS", "3")))
    max_facts: int = field(default_factory=lambda: int(_env("RC_MAX_FACTS", "12")))
    # Hybrid: graph facts plus this many vector chunks
    hybrid_k: int = field(default_factory=lambda: int(_env("RC_HYBRID_K", "2")))
    # How the graph is built: "rules" (offline, deterministic) or "llm" (uses the provider below)
    extractor: str = field(default_factory=lambda: _env("RC_EXTRACTOR", "rules"))
    # Answer model: "none" (retrieval-only scoring), "ollama" or "openai" (any OpenAI-compatible API)
    provider: str = field(default_factory=lambda: _env("RC_PROVIDER", "none"))
    model: str = field(default_factory=lambda: _env("RC_MODEL", "llama3.1:8b"))
    base_url: str = field(default_factory=lambda: _env("RC_BASE_URL", ""))
    api_key: str = field(default_factory=lambda: _env("RC_API_KEY", ""))
    timeout_s: float = field(default_factory=lambda: float(_env("RC_TIMEOUT_S", "60")))


def get_settings() -> Settings:
    return Settings()
