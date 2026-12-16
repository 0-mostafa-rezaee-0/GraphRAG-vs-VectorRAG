<h1 align="center">Backend</h1>

# 1. Purpose

The Python side of the project: the comparison engine (`ragcompare`) and the FastAPI service that exposes it to the frontend.

# 2. Contents

| Path | What it is |
| --- | --- |
| [`ragcompare/`](ragcompare/) | The package: corpus loading, vector index, triple extraction, knowledge graph, the three methods, evaluation, API |
| [`tests/`](tests/) | Unit, API and comparison-gate tests |
| `requirements.txt` | Runtime dependencies (FastAPI, httpx, pydantic, uvicorn) |
| `requirements-dev.txt` | Adds pytest |
| `pytest.ini` | Test settings (runs from this folder) |
| `Dockerfile` | Container for the API (build from the repository root) |

# 3. Usage

```bash
pip install -r requirements-dev.txt
pytest
uvicorn ragcompare.api:app --reload --port 8000
```

| Endpoint | What it returns |
| --- | --- |
| `GET /health` | Status, provider, extractor, index sizes |
| `POST /compare` | `{"question": ...}` → the context (and answer, if a model is set) from each method |
| `GET /graph` | All nodes and edges of the knowledge graph |
| `GET /questions` | The evaluation questions, for the UI's examples |
| `GET /eval/results` | The latest results file written by `eval/run_eval.py` |
