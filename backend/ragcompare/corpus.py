"""Load the Markdown corpus into chunks: one chunk per "## section", keeping title and section."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    section: str
    text: str


def _clean(lines: list[str]) -> str:
    # Drop blockquotes (the "this is synthetic data" note) and collapse whitespace.
    kept = [ln for ln in lines if ln.strip() and not ln.lstrip().startswith(">")]
    return re.sub(r"\s+", " ", " ".join(kept)).strip()


def load_corpus(corpus_dir: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(Path(corpus_dir).glob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        doc_id = path.stem
        title, section, buf = doc_id, "", []
        n = 0

        def flush() -> None:
            nonlocal n, buf
            text = _clean(buf)
            if text and section:
                n += 1
                chunks.append(Chunk(f"{doc_id}#{n}", doc_id, title, section, text))
            buf = []

        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                title = line[2:].strip()
            elif line.startswith("## "):
                flush()
                section = line[3:].strip()
            else:
                buf.append(line)
        flush()
    if not chunks:
        raise ValueError(f"No chunks found in {corpus_dir}")
    return chunks


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
