"""Vector RAG retriever: TF-IDF vectors and cosine similarity, written from scratch.

Sparse TF-IDF keeps the project free, offline and deterministic. The interface is the
same one a dense-embedding retriever would have (embed the question, rank chunks by
cosine), so swapping in an embedding model changes one class, not the comparison.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from .corpus import Chunk

STOPWORDS = frozenset(
    """a an and are as at be by can could do does did for from has have how i if in into is it
    its of on or so that the their them then there these this to was we what when where which
    who whom why will with you your not no than too very just also any about up out own""".split()
)


def stem(token: str) -> str:
    """Crude suffix stripper applied the same way to questions and documents."""
    for suffix in ("ing", "ed", "es", "s"):
        if token.endswith(suffix) and len(token) - len(suffix) >= 4 and not token.endswith("ss"):
            return token[: -len(suffix)]
    return token


def tokenize(text: str) -> list[str]:
    return [stem(t) for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


@dataclass(frozen=True)
class VectorHit:
    chunk: Chunk
    score: float


class VectorIndex:
    def __init__(self, chunks: list[Chunk]) -> None:
        if not chunks:
            raise ValueError("VectorIndex needs at least one chunk")
        self.chunks = chunks
        docs = [tokenize(f"{c.section} {c.text}") for c in chunks]
        df: Counter[str] = Counter()
        for d in docs:
            df.update(set(d))
        n = len(docs)
        self.idf = {t: math.log((1 + n) / (1 + f)) + 1.0 for t, f in df.items()}
        self.vectors = [self._embed_tokens(d) for d in docs]

    def _embed_tokens(self, tokens: list[str]) -> dict[str, float]:
        tf = Counter(t for t in tokens if t in self.idf)
        vec = {t: (1 + math.log(c)) * self.idf[t] for t, c in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def embed(self, text: str) -> dict[str, float]:
        return self._embed_tokens(tokenize(text))

    @staticmethod
    def cosine(a: dict[str, float], b: dict[str, float]) -> float:
        if len(a) > len(b):
            a, b = b, a
        return sum(v * b.get(t, 0.0) for t, v in a.items())

    def search(self, query: str, k: int = 3) -> list[VectorHit]:
        q = self.embed(query)
        if not q:
            return []
        scored = [(self.cosine(q, v), i) for i, v in enumerate(self.vectors)]
        scored = [s for s in scored if s[0] > 0]
        scored.sort(key=lambda s: (-s[0], s[1]))
        return [VectorHit(self.chunks[i], round(s, 4)) for s, i in scored[:k]]
