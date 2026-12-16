<h1 align="center">Tests</h1>

# 1. Purpose

Proof that each step works and that the comparison's main finding does not silently change. No network and no API key are needed: LLM calls are mocked.

# 2. Contents

| File | What it checks |
| --- | --- |
| `conftest.py` | Shared fixtures: offline settings, the corpus, one `Comparator` |
| `test_corpus.py` | One chunk per section, synthetic-data note not indexed, titles kept |
| `test_vector.py` | Tokenizing, unit-length vectors, ranking |
| `test_extract.py` | All 10 relation types extracted, JSON parsing of model output, a mocked Ollama extractor |
| `test_graph.py` | Duplicate edges, entity linking, the hop limit, the no-entity fallback |
| `test_methods.py` | Every method returns context; graph finds a 3-hop answer that vector misses |
| `test_api.py` | The HTTP endpoints and input validation |
| `test_eval_gate.py` | Runs the full comparison and fails if the pattern breaks; checks the model-scoring path |

# 3. Usage

```bash
cd backend
pytest              # all 36 tests, about 1 second
pytest -k graph     # only graph tests
```
