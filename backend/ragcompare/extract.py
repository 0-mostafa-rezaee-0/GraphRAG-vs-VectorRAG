"""Turn text into (subject, relation, object) triples.

Two extractors share one interface:
- RuleExtractor: offline and deterministic. Sentence patterns cover the relation
  types this corpus uses. CI builds the graph with it, so results are reproducible.
- LLMExtractor: asks a model (Ollama or any OpenAI-compatible API) for JSON triples.
  This is the general GraphRAG recipe and works on any corpus.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from typing import Protocol

import httpx

from .config import Settings
from .corpus import Chunk, split_sentences

RELATIONS = (
    "leads",
    "member_of",
    "based_at",
    "located_in",
    "run_by",
    "uses",
    "made_by",
    "headquartered_in",
    "depends_on",
    "partners_on",
)

NAME = r"([A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)*)"
PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(rf"^{NAME} leads the {NAME}"), "leads"),
    (re.compile(rf"^{NAME} is a member of the {NAME}"), "member_of"),
    (re.compile(rf"^(?:The )?{NAME} is based at {NAME}"), "based_at"),
    (re.compile(rf"^{NAME} is located in {NAME}"), "located_in"),
    (re.compile(rf"^{NAME} is run by the {NAME}"), "run_by"),
    (re.compile(rf"^{NAME} uses the {NAME}"), "uses"),
    (re.compile(rf"^(?:The )?{NAME} is made by {NAME}"), "made_by"),
    (re.compile(rf"^{NAME} is headquartered in {NAME}"), "headquartered_in"),
    (re.compile(rf"^{NAME} depends on {NAME}"), "depends_on"),
    (re.compile(rf"partners with {NAME} on {NAME}"), "partners_on"),
]


@dataclass(frozen=True)
class Triple:
    subject: str
    relation: str
    object: str
    source: str  # chunk id the fact came from
    sentence: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

    def as_text(self) -> str:
        return f"{self.subject} {self.relation.replace('_', ' ')} {self.object}."


def _norm(name: str) -> str:
    return re.sub(r"^The ", "", name.strip())


class Extractor(Protocol):
    name: str

    def extract(self, chunk: Chunk) -> list[Triple]: ...


class RuleExtractor:
    name = "rules"

    def extract(self, chunk: Chunk) -> list[Triple]:
        triples: list[Triple] = []
        for sentence in split_sentences(chunk.text):
            for pattern, relation in PATTERNS:
                m = pattern.search(sentence)
                if m:
                    triples.append(Triple(_norm(m.group(1)), relation, _norm(m.group(2)), chunk.chunk_id, sentence))
        return triples


EXTRACTION_PROMPT = f"""Extract facts from the text as JSON: {{"triples": [["subject", "relation", "object"], ...]}}.
Use only these relations: {", ".join(RELATIONS)}.
Use full proper names exactly as written (no leading "The"). Return only JSON."""


def parse_llm_triples(raw: str, chunk: Chunk) -> list[Triple]:
    """Parse a model's JSON reply, keeping only well-formed triples with known relations."""
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        return []
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return []
    out: list[Triple] = []
    for item in data.get("triples", []):
        if isinstance(item, list) and len(item) == 3 and all(isinstance(x, str) for x in item):
            s, r, o = (_norm(x) for x in item)
            r = r.lower().replace(" ", "_")
            if r in RELATIONS and s and o:
                out.append(Triple(s, r, o, chunk.chunk_id, ""))
    return out


class LLMExtractor:
    name = "llm"

    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        from .llm import build_chat

        self.chat = build_chat(settings, client)
        if self.chat is None:
            raise ValueError("RC_EXTRACTOR=llm needs RC_PROVIDER=ollama or openai")

    def extract(self, chunk: Chunk) -> list[Triple]:
        raw = self.chat.complete(EXTRACTION_PROMPT, f"Text:\n{chunk.section}. {chunk.text}")
        return parse_llm_triples(raw, chunk)


def build_extractor(settings: Settings, client: httpx.Client | None = None) -> Extractor:
    if settings.extractor == "rules":
        return RuleExtractor()
    if settings.extractor == "llm":
        return LLMExtractor(settings, client)
    raise ValueError(f"Unknown RC_EXTRACTOR: {settings.extractor!r}")
