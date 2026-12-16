"""A small in-memory knowledge graph and the Graph RAG retrieval walk.

No graph database is needed at this size: nodes are entity names, edges are triples,
and adjacency is kept in both directions so "who leads the team based at X" can walk
edges backwards. Neo4j or NetworkX would slot in behind the same methods.
"""

from __future__ import annotations

import re
from collections import defaultdict, deque
from dataclasses import dataclass

from .extract import Triple
from .vector import tokenize

# Words a question uses when it asks about each relation. Matched after tokenizing.
RELATION_HINTS: dict[str, str] = {
    "leads": "lead leads led leader head who",
    "member_of": "member members belong belongs people person team",
    "based_at": "based site work works where team teams",
    "located_in": "located city where work works",
    "run_by": "run runs team project projects",
    "uses": "use uses used instrument scanner sequencer",
    "made_by": "make makes made company manufacturer supplier",
    "headquartered_in": "headquartered headquarters city where",
    "depends_on": "depend depends dependency project projects",
    "partners_on": "partner partners hospital clinic partnership",
}
HINT_TOKENS = {rel: set(tokenize(words)) for rel, words in RELATION_HINTS.items()}


@dataclass(frozen=True)
class Fact:
    triple: Triple
    hop: int
    score: float


class KnowledgeGraph:
    def __init__(self, triples: list[Triple]) -> None:
        self.triples: list[Triple] = []
        self.adj: dict[str, list[int]] = defaultdict(list)
        seen: set[tuple[str, str, str]] = set()
        for t in triples:
            key = (t.subject, t.relation, t.object)
            if key in seen:
                continue
            seen.add(key)
            idx = len(self.triples)
            self.triples.append(t)
            self.adj[t.subject].append(idx)
            self.adj[t.object].append(idx)

    @property
    def nodes(self) -> list[str]:
        return sorted(self.adj)

    def link_entities(self, question: str) -> list[str]:
        """Entities named in the question. Longest names win, so "Imaging Team" beats "Team"."""
        q = question.lower()
        found: list[str] = []
        for name in sorted(self.adj, key=len, reverse=True):
            pattern = r"\b" + re.escape(name.lower()) + r"\b"
            if re.search(pattern, q) and not any(name.lower() in f.lower() for f in found):
                found.append(name)
        return found

    def _relevance(self, relation: str, q_tokens: set[str]) -> float:
        return float(len(HINT_TOKENS.get(relation, set()) & q_tokens))

    def retrieve(self, question: str, max_hops: int = 3, max_facts: int = 12) -> tuple[list[str], list[Fact]]:
        q_tokens = set(tokenize(question))
        seeds = self.link_entities(question)
        if not seeds:
            # No entity named: fall back to facts whose relation matches the question's words.
            facts = [Fact(t, 1, self._relevance(t.relation, q_tokens)) for t in self.triples]
            facts = [f for f in facts if f.score > 0]
            facts.sort(key=lambda f: -f.score)
            return [], facts[:max_facts]

        # Breadth-first walk; an edge's hop is how far its nearer end is from a seed, plus one.
        dist = {s: 0 for s in seeds}
        queue = deque(seeds)
        edge_hop: dict[int, int] = {}
        while queue:
            node = queue.popleft()
            if dist[node] >= max_hops:
                continue
            for idx in self.adj[node]:
                edge_hop.setdefault(idx, dist[node] + 1)
                t = self.triples[idx]
                other = t.object if t.subject == node else t.subject
                if other not in dist:
                    dist[other] = dist[node] + 1
                    queue.append(other)

        facts = [
            Fact(self.triples[i], hop, self._relevance(self.triples[i].relation, q_tokens) + 1.0 / hop)
            for i, hop in edge_hop.items()
        ]
        facts.sort(key=lambda f: (-f.score, f.hop))
        return seeds, facts[:max_facts]

    def to_dict(self) -> dict[str, object]:
        return {
            "nodes": [{"id": n, "degree": len(self.adj[n])} for n in self.nodes],
            "edges": [t.to_dict() for t in self.triples],
        }
