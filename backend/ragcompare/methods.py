"""The three retrieval strategies under test, each returning the context an LLM would see.

- vector: top-k chunks by cosine similarity.
- graph:  facts found by walking the knowledge graph from the entities in the question.
- hybrid: graph facts plus a few vector chunks (relationships and descriptive text).
"""

from __future__ import annotations

import math
import time
from dataclasses import asdict, dataclass, field

from .config import Settings
from .corpus import Chunk, load_corpus
from .extract import build_extractor
from .graph import KnowledgeGraph
from .vector import VectorIndex

METHODS = ("vector", "graph", "hybrid")


def estimate_tokens(text: str) -> int:
    """About 4 characters per token for English: close enough to compare context sizes."""
    return math.ceil(len(text) / 4)


@dataclass
class ContextItem:
    kind: str  # "chunk" | "fact"
    text: str
    source: str
    score: float


@dataclass
class Context:
    method: str
    items: list[ContextItem]
    entities: list[str] = field(default_factory=list)
    latency_ms: float = 0.0

    @property
    def text(self) -> str:
        return "\n".join(i.text for i in self.items)

    @property
    def tokens(self) -> int:
        return estimate_tokens(self.text)

    def to_dict(self) -> dict[str, object]:
        d = asdict(self)
        d["tokens"] = self.tokens
        return d


class Comparator:
    """Builds both indexes once, then answers the same question with every method."""

    def __init__(self, settings: Settings, chunks: list[Chunk] | None = None) -> None:
        self.settings = settings
        self.chunks = chunks or load_corpus(settings.corpus_dir)
        t0 = time.perf_counter()
        self.vector = VectorIndex(self.chunks)
        self.vector_build_ms = (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter()
        extractor = build_extractor(settings)
        triples = [t for c in self.chunks for t in extractor.extract(c)]
        self.graph = KnowledgeGraph(triples)
        self.graph_build_ms = (time.perf_counter() - t0) * 1000

    def _vector_items(self, question: str, k: int) -> list[ContextItem]:
        return [
            ContextItem("chunk", f"{h.chunk.section}: {h.chunk.text}", h.chunk.chunk_id, h.score)
            for h in self.vector.search(question, k)
        ]

    def _graph_items(self, question: str) -> tuple[list[str], list[ContextItem]]:
        seeds, facts = self.graph.retrieve(question, self.settings.max_hops, self.settings.max_facts)
        items = [ContextItem("fact", f.triple.as_text(), f.triple.source, round(f.score, 3)) for f in facts]
        return seeds, items

    def retrieve(self, method: str, question: str) -> Context:
        t0 = time.perf_counter()
        if method == "vector":
            ctx = Context("vector", self._vector_items(question, self.settings.vector_k))
        elif method == "graph":
            seeds, items = self._graph_items(question)
            ctx = Context("graph", items, seeds)
        elif method == "hybrid":
            seeds, items = self._graph_items(question)
            ctx = Context("hybrid", items + self._vector_items(question, self.settings.hybrid_k), seeds)
        else:
            raise ValueError(f"Unknown method: {method!r}")
        ctx.latency_ms = round((time.perf_counter() - t0) * 1000, 3)
        return ctx
