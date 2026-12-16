"""Chat models behind one small interface, chosen by RC_PROVIDER.

- "none": no model. The comparison scores retrieval only (did the evidence reach the context?).
- "ollama": a local model through Ollama's chat API (free, runs on a laptop).
- "openai": any OpenAI-compatible endpoint (OpenAI, Groq, Gemini's OpenAI endpoint, vLLM, LM Studio).
"""

from __future__ import annotations

from typing import Protocol

import httpx

from .config import Settings

ANSWER_PROMPT = """Answer the question using ONLY the context.
Give the shortest complete answer (a name, a place, a list of names, or one short sentence).
If the context does not contain the answer, reply exactly: NOT_IN_CONTEXT"""


class Chat(Protocol):
    name: str

    def complete(self, system: str, user: str) -> str: ...


class OllamaChat:
    name = "ollama"

    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        self.model = settings.model
        self.url = (settings.base_url or "http://localhost:11434").rstrip("/") + "/api/chat"
        self.client = client or httpx.Client(timeout=settings.timeout_s)

    def complete(self, system: str, user: str) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "options": {"temperature": 0},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        }
        r = self.client.post(self.url, json=payload)
        r.raise_for_status()
        return r.json()["message"]["content"]


class OpenAICompatibleChat:
    name = "openai"

    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        if not settings.base_url:
            raise ValueError("RC_BASE_URL is required for the openai provider")
        self.model = settings.model
        self.url = settings.base_url.rstrip("/") + "/chat/completions"
        headers = {"Authorization": f"Bearer {settings.api_key}"} if settings.api_key else {}
        self.client = client or httpx.Client(timeout=settings.timeout_s, headers=headers)

    def complete(self, system: str, user: str) -> str:
        payload = {
            "model": self.model,
            "temperature": 0,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        }
        r = self.client.post(self.url, json=payload)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


def build_chat(settings: Settings, client: httpx.Client | None = None) -> Chat | None:
    provider = settings.provider.lower()
    if provider == "none":
        return None
    if provider == "ollama":
        return OllamaChat(settings, client)
    if provider == "openai":
        return OpenAICompatibleChat(settings, client)
    raise ValueError(f"Unknown RC_PROVIDER: {settings.provider!r}")


def answer(chat: Chat, question: str, context: str) -> str:
    return chat.complete(ANSWER_PROMPT, f"Context:\n{context}\n\nQuestion: {question}").strip()
