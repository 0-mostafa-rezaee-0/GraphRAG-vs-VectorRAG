## GraphRAG vs Vector RAG: results

Run 2026-12-16T11:10:27+00:00 · provider `none` · graph built with `rules` (33 nodes, 32 edges) · 26 chunks

Answer recall: share of questions where every gold answer reached the context.

| Method | Single-hop | Multi-hop | Aggregation | Descriptive | All | Chain recall (all) | Mean context tokens | Median latency (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| vector | 100% | 20% | 60% | 100% | **62%** | 62% | 120 | 0.03 |
| graph | 100% | 100% | 100% | 0% | **81%** | 81% | 101 | 0.09 |
| hybrid | 100% | 100% | 100% | 100% | **100%** | 100% | 184 | 0.11 |
