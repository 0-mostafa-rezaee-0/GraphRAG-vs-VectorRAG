"""FastAPI app: ask one question, see what each retrieval method would hand the model.

Run from backend/:  uvicorn ragcompare.api:app --reload
"""

from __future__ import annotations

import json
from functools import lru_cache

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import __version__
from .config import get_settings
from .evaluate import load_questions, run
from .llm import answer, build_chat
from .methods import METHODS, Comparator

app = FastAPI(title="GraphRAG vs Vector RAG", version=__version__)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@lru_cache(maxsize=1)
def get_comparator() -> Comparator:
    return Comparator(get_settings())


class CompareRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.get("/health")
def health() -> dict:
    s = get_settings()
    comp = get_comparator()
    return {
        "status": "ok",
        "provider": s.provider,
        "extractor": s.extractor,
        "chunks": len(comp.chunks),
        "graph_edges": len(comp.graph.triples),
    }


@app.post("/compare")
def compare(req: CompareRequest) -> dict:
    comp = get_comparator()
    chat = build_chat(comp.settings)
    results = []
    for method in METHODS:
        ctx = comp.retrieve(method, req.question)
        item = ctx.to_dict()
        item["answer"] = answer(chat, req.question, ctx.text) if chat is not None else None
        results.append(item)
    return {"question": req.question, "provider": comp.settings.provider, "results": results}


@app.get("/graph")
def graph() -> dict:
    return get_comparator().graph.to_dict()


@app.get("/questions")
def questions() -> list[dict]:
    s = get_settings()
    return [{k: q[k] for k in ("id", "category", "question")} for q in load_questions(s.questions_path)]


@app.get("/eval/results")
def eval_results() -> dict:
    path = get_settings().results_path
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    # No saved run (for example a slim deploy): score retrieval now. Offline mode takes milliseconds.
    if get_settings().provider != "none":
        raise HTTPException(404, "No results yet. Run: python eval/run_eval.py")
    return _live_results()


@lru_cache(maxsize=1)
def _live_results() -> dict:
    comp = get_comparator()
    return run(comp.settings, comparator=comp)
