# Evaluation

## 1. Question set

26 questions in `eval/questions.jsonl`, in four categories:

| Category | n | Example | What it needs |
| --- | --- | --- | --- |
| `single_hop` | 6 | Who leads the Imaging Team? | One fact in one section |
| `multi_hop` | 10 | Which company makes the scanner used by the project that Project Beacon depends on? | A chain of 3 or 4 entities across files |
| `aggregation` | 5 | Which projects are run by teams based at North Campus? | A set gathered from several files |
| `descriptive` | 5 | How many beds does St Brigid Hospital have? | Prose that is not a graph edge |

## 2. Metrics

| Metric | Rule |
| --- | --- |
| Answer recall | 1 if **every** string in `answers` appears in the context (case-insensitive), else 0 |
| Chain recall | 1 if **every** entity in `chain` appears in the context. Stricter: the whole path must be there, not only the final answer |
| Mean context tokens | Context characters ÷ 4, a standard rough token estimate, averaged over questions |
| Median latency | Retrieval time per question in milliseconds (index building is reported separately) |
| Answer accuracy | Only with a model: 1 if every gold answer string appears in the model's reply |

Answer recall is an **upper bound** on answer accuracy: a model cannot answer from evidence that never reached it.

## 3. Main results (offline)

| Method | Single-hop | Multi-hop | Aggregation | Descriptive | All | Chain recall | Mean tokens |
| --- | --- | --- | --- | --- | --- | --- | --- |
| vector (k=3) | 100% | 20% | 60% | 100% | 62% | 62% | 120 |
| graph | 100% | 100% | 100% | 0% | 81% | 81% | 101 |
| hybrid | 100% | 100% | 100% | 100% | 100% | 100% | 184 |

Retrieval latency is well under 1 ms for every method at this size, so it does not separate them here; it would matter with a graph database or an embedding model.

## 4. Sensitivity: is vector search just under-budgeted?

A fair objection: give vector search more chunks and it may catch up. Sweep with `RC_VECTOR_K`:

| Vector k | Multi-hop | Aggregation | All | Mean tokens |
| --- | --- | --- | --- | --- |
| 3 | 20% | 60% | 62% | 120 |
| 5 | 40% | 60% | 69% | 183 |
| 8 | 60% | 100% | 85% | 240 |

At k=8 the context holds almost a third of the whole corpus and is more than twice the graph's size, and multi-hop recall is still 60%. On a real corpus with thousands of chunks, "retrieve a third of everything" is not an option.

The graph also has a budget. With `RC_MAX_FACTS=6` it drops to 80% on aggregation (the set no longer fits) with a 61-token context, still 100% on multi-hop.

## 5. How to read this honestly

- The corpus was written to contain cross-document relationships, so it favors the graph on those questions by design, and it was also written with descriptive facts that favor vectors. The point is the **pattern by question type**, not the exact percentages.
- The rule extractor produces a perfect graph for this corpus. Building the graph with an LLM (`RC_EXTRACTOR=llm`) is the realistic setting and will lower graph recall; measuring that gap is the next experiment.
- Reproduce everything with `python eval/run_eval.py`; the CI job posts the same table on every push.
