<h1 align="center">Evaluation</h1>

# 1. Purpose

The question set and the script that runs the comparison.

# 2. Contents

| Path | What it is |
| --- | --- |
| `questions.jsonl` | 26 questions: `single_hop`, `multi_hop`, `aggregation`, `descriptive` |
| `run_eval.py` | Runs every question through every method and writes the results |
| [`results/`](results/) | The latest results (JSON for the dashboard, Markdown for humans) |

Each question line has:

| Field | Meaning |
| --- | --- |
| `answers` | Strings that must all appear for the answer to count as found |
| `chain` | Every entity on the reasoning path (for chain recall) |

# 3. Usage

```bash
python eval/run_eval.py                                  # offline, retrieval only
RC_VECTOR_K=8 python eval/run_eval.py                    # give vector search a bigger budget
RC_PROVIDER=ollama RC_MODEL=llama3.1:8b python eval/run_eval.py   # also score model answers
```
