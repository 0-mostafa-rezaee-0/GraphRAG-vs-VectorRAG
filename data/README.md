<h1 align="center">Data</h1>

# 1. Purpose

The documents every method retrieves from. Both the vector index and the knowledge graph are built from the same files.

# 2. Contents

| Path | What it is |
| --- | --- |
| [`corpus/`](corpus/) | Six Markdown files about Kestrel Bio, a fictional research company |

# 3. Notes

To compare the methods on your own documents, point `RC_CORPUS_DIR` at a folder of Markdown files with `## section` headings, use `RC_EXTRACTOR=llm` to build the graph, and write a matching `eval/questions.jsonl`.
