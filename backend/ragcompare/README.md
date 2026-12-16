<h1 align="center">ragcompare (package)</h1>

# 1. Purpose

Everything needed to answer one question three ways and score the result, split so each step can be read, tested and replaced on its own.

# 2. Contents

| Module | What it does |
| --- | --- |
| `config.py` | Reads `RC_*` environment variables into one `Settings` dataclass |
| `corpus.py` | Splits Markdown files into one chunk per `## section`, keeping title and section |
| `vector.py` | TF-IDF vectors and cosine search, written from scratch |
| `extract.py` | Triple extraction: `RuleExtractor` (offline sentence patterns) and `LLMExtractor` (JSON triples from a model) |
| `graph.py` | In-memory knowledge graph: entity linking, breadth-first walk, fact ranking, relation fallback |
| `methods.py` | The three strategies (`vector`, `graph`, `hybrid`) behind one `Comparator.retrieve()` |
| `llm.py` | Chat clients for Ollama and OpenAI-compatible APIs, and the answer prompt |
| `evaluate.py` | Runs every question through every method; computes recall, tokens, latency, optional answer accuracy |
| `api.py` | FastAPI app |

# 3. Usage

```python
from ragcompare.config import get_settings
from ragcompare.methods import Comparator

comp = Comparator(get_settings())
for method in ("vector", "graph", "hybrid"):
    ctx = comp.retrieve(method, "In which city does Farid Haddad's team work?")
    print(method, ctx.tokens, "Denver" in ctx.text)
```
