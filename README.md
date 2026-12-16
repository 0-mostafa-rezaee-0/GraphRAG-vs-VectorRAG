<h1 align="center">GraphRAG vs Vector RAG</h1>

<p align="center">
  <b>A measured comparison: when does a knowledge graph beat vector search for retrieval-augmented generation, and when does it not?</b><br>
  FastAPI · Next.js · TF-IDF vector search and a knowledge-graph walk, both written from scratch · hybrid retrieval · pluggable LLM (offline, Ollama, any OpenAI-compatible API) · CI comparison gate
</p>

<p align="center">
  <img alt="tests" src="https://img.shields.io/badge/tests-36%20passing-2E7D32">
  <img alt="multi-hop recall" src="https://img.shields.io/badge/multi--hop%20recall-graph%20100%25%20vs%20vector%2020%25-2E7D32">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-blue">
</p>

<p align="center">
  <b>Live demo:</b> <a href="https://graphrag-vs-vectorrag.vercel.app">graphrag-vs-vectorrag.vercel.app</a> · API: <a href="https://graphrag-vs-vectorrag-api.vercel.app/health">graphrag-vs-vectorrag-api.vercel.app</a><br>
  <sub>Runs on the free Vercel plan with rule-based graph extraction: no model and no API key needed.</sub>
</p>

<details>
<summary><b>Table of Contents</b></summary>

- [1. Why this project](#1-why-this-project)
- [2. Results](#2-results)
- [3. How it works](#3-how-it-works)
- [4. Quick start](#4-quick-start)
- [5. Choosing an LLM provider](#5-choosing-an-llm-provider)
- [6. Experimental design](#6-experimental-design)
- [7. Repository structure](#7-repository-structure)
- [8. Testing and CI](#8-testing-and-ci)
- [9. Limitations](#9-limitations)
- [10. Roadmap](#10-roadmap)
- [11. License](#11-license)

</details>

# 1. Why this project

"Use GraphRAG" has become common advice, usually without numbers. The honest answer depends on the question:

- **Single-hop** ("Who leads the Imaging Team?"): the answer sits in one passage. Vector search finds it.
- **Multi-hop** ("In which city does Farid Haddad's team work?"): the answer is a chain across documents (person → team → site → city). No single passage contains it, so top-k vector search usually returns the first link and stops.
- **Aggregation** ("Which projects are run by teams based at North Campus?"): the answer is a set spread over many documents.
- **Descriptive** ("What does Project Lantern study?"): the answer is prose that never became a graph edge. Here a pure graph has nothing to offer.

This repository answers the same 26 questions with three retrieval strategies, under the same budget, and measures what reaches the model's context. It runs fully offline with no API key, so anyone can reproduce every number.

# 2. Results

Offline run (`RC_PROVIDER=none`, graph built with the rule extractor). **Answer recall** = share of questions where every gold answer reached the context, the upper bound on what any model can answer correctly.

| Method | Single-hop | Multi-hop | Aggregation | Descriptive | All | Mean context tokens |
| --- | --- | --- | --- | --- | --- | --- |
| Vector (top-3 chunks) | 100% | 20% | 60% | 100% | 62% | 120 |
| Graph (3-hop walk, 12 facts) | 100% | **100%** | **100%** | 0% | 81% | **101** |
| Hybrid (12 facts + 2 chunks) | 100% | 100% | 100% | 100% | **100%** | 184 |

What it shows:

1. **Graphs win on relationships.** On multi-hop questions the graph walk found the full chain every time; top-3 vector search found it 2 times in 10, and used more context to do it (120 vs 101 tokens on average).
2. **Graphs lose on prose.** Descriptive facts ("trained as a research nurse", "600 beds") are not edges, so the pure graph scored 0% there.
3. **Hybrid gets both, for about 50% more context tokens** than vector alone.
4. **More vector chunks only partly closes the gap.** Vector with k=8 (a third of the corpus) reaches 60% on multi-hop at 240 tokens, still below the graph at 101 tokens. Full sweep: [docs/evaluation.md](docs/evaluation.md).

Read these numbers as a pattern on a small, controlled corpus, not as a general benchmark. Section [9](#9-limitations) lists what they do not show.

# 3. How it works

```mermaid
flowchart LR
    D[Markdown corpus] --> C[Chunks<br/>one per section]
    C --> V[TF-IDF vectors]
    C --> E[Triple extraction<br/>rules or LLM]
    E --> G[Knowledge graph<br/>32 edges]
    Q[Question] --> VS[Vector search<br/>top-k by cosine]
    Q --> L[Entity linking]
    L --> W[Graph walk<br/>up to 3 hops, ranked facts]
    V --> VS
    G --> W
    VS --> X1[Vector context]
    W --> X2[Graph context]
    W --> X3[Hybrid context]
    VS --> X3
    X1 & X2 & X3 --> S[Scoring<br/>recall, tokens, latency<br/>+ optional LLM answers]
```

1. **Chunk:** each `## section` of a Markdown file becomes one chunk with its title and section.
2. **Vector index:** TF-IDF vectors with cosine similarity, written from scratch. The interface is the same as a dense-embedding retriever's, so the comparison does not depend on it.
3. **Graph build:** an extractor turns each sentence into `(subject, relation, object)` triples. `rules` is offline and deterministic (used in CI); `llm` asks a model for JSON triples and works on any corpus.
4. **Graph retrieval:** entities named in the question are linked to graph nodes, a breadth-first walk collects edges up to 3 hops away, and facts are ranked by hop distance and by how well the relation matches the question's words ("city" → `located_in`). If no entity is named, it falls back to relation matching ("Which projects depend on another project?").
5. **Scoring:** each method's context is checked for the gold answers and the full reasoning chain; tokens and latency are recorded. With a model configured, each context is also answered and scored.

More detail: [docs/architecture.md](docs/architecture.md).

# 4. Quick start

**Requirements:** Python 3.11+ and Node.js 20+. No API key needed.

```bash
git clone https://github.com/0-mostafa-rezaee-0/GraphRAG-vs-VectorRAG.git
cd GraphRAG-vs-VectorRAG

# 1) Backend
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements-dev.txt
cd backend && pytest && cd ..                 # 36 tests, about 1 second
python eval/run_eval.py                       # prints the results table
uvicorn ragcompare.api:app --app-dir backend --reload --port 8000

# 2) Frontend (new terminal)
cd frontend
cp .env.example .env.local
npm install
npm run dev                                   # http://localhost:3000
```

The app has three pages: **Compare** (one question, three columns of context), **Graph** (the knowledge graph with the walked facts highlighted) and **Evaluation** (the results table and a per-question grid).

Try the API directly:

```bash
curl -s localhost:8000/compare -H 'Content-Type: application/json' \
  -d '{"question": "In which city does Farid Haddad'"'"'s team work?"}' | python -m json.tool
```

Or with Docker (backend only): `docker build -f backend/Dockerfile -t ragcompare . && docker run -p 8000:8000 ragcompare`.

# 5. Choosing an LLM provider

Two settings use a model, both optional (see [.env.example](.env.example)):

| Setting | Values | What it changes |
| --- | --- | --- |
| `RC_PROVIDER` | `none` (default), `ollama`, `openai` | `none` scores retrieval only. A provider also answers each question from each context and reports answer accuracy. |
| `RC_EXTRACTOR` | `rules` (default), `llm` | `llm` builds the graph with the model instead of sentence patterns (the general GraphRAG recipe). |

```bash
# Free and local
ollama pull llama3.1:8b
RC_PROVIDER=ollama RC_MODEL=llama3.1:8b python eval/run_eval.py

# Any OpenAI-compatible endpoint (OpenAI, Groq, vLLM, LM Studio...)
RC_PROVIDER=openai RC_BASE_URL=https://api.groq.com/openai/v1 RC_API_KEY=... RC_MODEL=llama-3.1-8b-instant \
  RC_EXTRACTOR=llm python eval/run_eval.py
```

Comparing `RC_EXTRACTOR=rules` with `llm` shows how much graph quality, not graph retrieval, drives the result.

# 6. Experimental design

- **One corpus, one budget, three methods.** Every method sees the same documents and question; only retrieval differs.
- **Four question types**, 26 questions in [eval/questions.jsonl](eval/questions.jsonl): 6 single-hop, 10 multi-hop (3 or 4 entities on the chain), 5 aggregation, 5 descriptive.
- **Two retrieval metrics:** *answer recall* (every gold answer is in the context) and *chain recall* (every entity on the reasoning path is in the context, so a lucky co-mention does not count as reasoning).
- **Cost and speed:** context size in estimated tokens (about 4 characters per token) and median retrieval latency.
- **Model-independent first.** Retrieval is scored without a model, so results don't depend on one LLM's quirks; answer accuracy with a model is a second, optional layer.
- **Regression gate.** The pattern above is asserted in CI, so a change that breaks it fails the build.

Scoring details and the sensitivity sweep: [docs/evaluation.md](docs/evaluation.md).

# 7. Repository structure

```text
GraphRAG-vs-VectorRAG/
├── backend/            FastAPI service and the comparison engine
│   ├── ragcompare/     corpus, vector, extract, graph, methods, llm, evaluate, api
│   └── tests/          unit, API and comparison-gate tests
├── data/corpus/        the documents (a synthetic research company)
├── eval/               questions, run script, results
├── frontend/           Next.js app: side-by-side compare page, graph view, evaluation table
├── docs/               architecture and evaluation notes
└── .github/workflows/  CI: tests, results table, frontend build
```

Every folder has its own README that explains what is inside.

# 8. Testing and CI

- `backend/tests/` covers chunking, TF-IDF vectors, both extractors (LLM calls are mocked with `httpx.MockTransport`), entity linking, the hop limit, the fallback, all three methods and the API.
- `test_eval_gate.py` runs the full comparison and fails the build if the pattern breaks: graph multi-hop recall at least 90%, vector descriptive recall at least 80%, hybrid overall at least 90%.
- GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs the tests, posts the results table to the job summary, and type-checks and builds the frontend.

# 9. Limitations

- **Small, designed corpus.** 26 chunks and 26 questions, written so that relationships span documents. Real corpora are messier; the pattern is the finding, not the exact percentages.
- **Clean graph.** The rule extractor gives a perfect graph for this corpus. An LLM-built graph will miss and invent edges; run with `RC_EXTRACTOR=llm` to measure that.
- **Sparse vectors.** TF-IDF, not dense embeddings. Embeddings help with paraphrase but do not fix multi-hop: the chain still lives in several documents.
- **Retrieval recall is an upper bound.** A model can still fail to use evidence it was given; the optional provider run measures that.

# 10. Roadmap

- [ ] Dense embeddings (a small open model) as a fourth method
- [ ] LLM-built graph vs rule-built graph: edge precision and recall
- [ ] A larger open corpus with a public multi-hop question set
- [ ] Neo4j AuraDB Free backend behind the same graph interface

# 11. License

MIT. See [LICENSE](LICENSE). The documents in `data/corpus/` describe a fictional company and are synthetic.
