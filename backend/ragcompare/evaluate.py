"""Run every question through every method and score the result.

Offline scores (no model needed) measure what reached the context:
- answer_recall: every gold answer string appears in the context.
- chain_recall:  every entity on the reasoning chain appears (the full path, not just the end).
These are an upper bound on answer accuracy: a model cannot answer from evidence it never saw.

With RC_PROVIDER set, each context is also sent to the model and answer_accuracy is scored
by checking that every gold answer string appears in the model's reply.
"""

from __future__ import annotations

import json
import statistics
from datetime import datetime, timezone
from pathlib import Path

from .config import Settings
from .llm import answer, build_chat
from .methods import METHODS, Comparator

CATEGORIES = ("single_hop", "multi_hop", "aggregation", "descriptive")


def load_questions(path: Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def contains_all(text: str, needles: list[str]) -> bool:
    low = text.lower()
    return all(n.lower() in low for n in needles)


def _mean(values: list[float]) -> float | None:
    return round(statistics.mean(values), 3) if values else None


def run(settings: Settings, comparator: Comparator | None = None, chat=None) -> dict:
    comp = comparator or Comparator(settings)
    chat = chat if chat is not None else build_chat(settings)
    questions = load_questions(settings.questions_path)
    rows = []
    for q in questions:
        for method in METHODS:
            ctx = comp.retrieve(method, q["question"])
            row = {
                "id": q["id"],
                "category": q["category"],
                "question": q["question"],
                "method": method,
                "answer_recall": contains_all(ctx.text, q["answers"]),
                "chain_recall": contains_all(ctx.text, q["chain"]),
                "tokens": ctx.tokens,
                "latency_ms": ctx.latency_ms,
                "entities": ctx.entities,
            }
            if chat is not None:
                reply = answer(chat, q["question"], ctx.text)
                row["answer"] = reply
                row["answer_correct"] = contains_all(reply, q["answers"])
            rows.append(row)

    summary: dict[str, dict] = {}
    for method in METHODS:
        mrows = [r for r in rows if r["method"] == method]
        per_cat = {}
        for cat in ("all",) + CATEGORIES:
            sel = mrows if cat == "all" else [r for r in mrows if r["category"] == cat]
            per_cat[cat] = {
                "n": len(sel),
                "answer_recall": _mean([float(r["answer_recall"]) for r in sel]),
                "chain_recall": _mean([float(r["chain_recall"]) for r in sel]),
                "answer_accuracy": _mean([float(r["answer_correct"]) for r in sel if "answer_correct" in r]),
                "mean_tokens": _mean([r["tokens"] for r in sel]),
                "median_latency_ms": round(statistics.median([r["latency_ms"] for r in sel]), 3) if sel else None,
            }
        summary[method] = per_cat

    return {
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "config": {
            "provider": settings.provider,
            "model": settings.model if settings.provider != "none" else None,
            "extractor": settings.extractor,
            "vector_k": settings.vector_k,
            "max_hops": settings.max_hops,
            "max_facts": settings.max_facts,
            "hybrid_k": settings.hybrid_k,
        },
        "index": {
            "chunks": len(comp.chunks),
            "graph_nodes": len(comp.graph.nodes),
            "graph_edges": len(comp.graph.triples),
            "vector_build_ms": round(comp.vector_build_ms, 2),
            "graph_build_ms": round(comp.graph_build_ms, 2),
        },
        "summary": summary,
        "rows": rows,
    }


def _pct(x: float | None) -> str:
    return "n/a" if x is None else f"{x * 100:.0f}%"


def to_markdown(result: dict) -> str:
    cfg, idx, s = result["config"], result["index"], result["summary"]
    lines = [
        "## GraphRAG vs Vector RAG: results",
        "",
        f"Run {result['run_at']} · provider `{cfg['provider']}` · graph built with `{cfg['extractor']}` "
        f"({idx['graph_nodes']} nodes, {idx['graph_edges']} edges) · {idx['chunks']} chunks",
        "",
        "Answer recall: share of questions where every gold answer reached the context.",
        "",
        "| Method | Single-hop | Multi-hop | Aggregation | Descriptive | All | Chain recall (all) | Mean context tokens | Median latency (ms) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for m in METHODS:
        c = s[m]
        lines.append(
            f"| {m} | {_pct(c['single_hop']['answer_recall'])} | {_pct(c['multi_hop']['answer_recall'])} | "
            f"{_pct(c['aggregation']['answer_recall'])} | {_pct(c['descriptive']['answer_recall'])} | "
            f"**{_pct(c['all']['answer_recall'])}** | {_pct(c['all']['chain_recall'])} | "
            f"{c['all']['mean_tokens']:.0f} | {c['all']['median_latency_ms']:.2f} |"
        )
    if cfg["provider"] != "none":
        lines += ["", "| Method | Answer accuracy (model) |", "| --- | --- |"]
        lines += [f"| {m} | {_pct(s[m]['all']['answer_accuracy'])} |" for m in METHODS]
    return "\n".join(lines) + "\n"


def write(result: dict, results_path: Path) -> None:
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (results_path.parent / "report.md").write_text(to_markdown(result), encoding="utf-8")
