<h1 align="center">graph</h1>

# 1. Purpose

The `/graph` page: draws the knowledge graph and shows how a question is answered by walking it.

# 2. Contents

| File | What it does |
| --- | --- |
| `page.tsx` | Fetches `/graph`, lays it out with a small force-directed algorithm written in the file (no graph library), and on **Walk** highlights the facts the graph method selected. Starting entities are outlined in green. |
