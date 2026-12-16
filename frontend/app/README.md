<h1 align="center">app</h1>

# 1. Purpose

Next.js App Router pages and global styles.

# 2. Contents

| Path | Route | What it shows |
| --- | --- | --- |
| `layout.tsx` | all | Top bar and navigation |
| `page.tsx` | `/` | A question box and three columns (vector, graph, hybrid) with each method's context, token count and latency, plus the model's answer when a provider is set |
| [`graph/`](graph/) | `/graph` | The whole knowledge graph, with the facts used for a question highlighted |
| [`eval/`](eval/) | `/eval` | The results table by question type and a per-question found/missed grid |
| `globals.css` | all | Plain CSS, no framework |
