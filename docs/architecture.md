# Architecture

## 1. Shared start

`corpus.load_corpus()` reads every Markdown file in `data/corpus/` and makes one chunk per `## section` (26 chunks). Both retrievers are built from the same chunks, once, when the `Comparator` starts.

## 2. Vector RAG

1. Each chunk (section heading + text) is tokenized: lowercase words, stopwords removed, a crude suffix stemmer.
2. Each chunk becomes a TF-IDF vector, `(1 + log tf) × idf`, normalized to unit length.
3. The question is embedded the same way; chunks are ranked by cosine similarity; the top `RC_VECTOR_K` (default 3) form the context.

Why it struggles with multi-hop: for *"In which city does Farid Haddad's team work?"* the best chunk is Farid's own section ("member of the Data Platform Team"). The team's site and the site's city live in other sections that share almost no words with the question.

## 3. Graph RAG

1. **Extract.** `RuleExtractor` matches ten sentence patterns, one per relation (`leads`, `member_of`, `based_at`, `located_in`, `run_by`, `uses`, `made_by`, `headquartered_in`, `depends_on`, `partners_on`). Each match is a triple that keeps the chunk id it came from. `LLMExtractor` asks a model for the same triples as JSON and drops anything malformed or with an unknown relation.
2. **Store.** `KnowledgeGraph` keeps triples and an adjacency list in both directions (33 nodes, 32 edges here), so walks can go "backwards" (team ← leads ← person).
3. **Link.** Graph node names found in the question become the start nodes. Longer names win, so "Imaging Team" is preferred over a shorter overlapping name.
4. **Walk.** Breadth-first search up to `RC_MAX_HOPS` (default 3). Each edge gets the hop distance of its nearer end plus one.
5. **Rank.** `score = relation match + 1 / hop`. *Relation match* counts question words that hint at the relation ("city" and "where" hint `located_in`; "makes" and "company" hint `made_by`). The top `RC_MAX_FACTS` (default 12) facts become the context, one line each: `Riverside Lab located in Porto.`
6. **Fallback.** If the question names no entity ("Which projects depend on another project?"), facts are chosen by relation match alone.

## 4. Hybrid

Graph facts first, then the top `RC_HYBRID_K` (default 2) vector chunks. Facts carry the relationships; chunks carry the descriptive prose that never became an edge.

## 5. Answering (optional)

With `RC_PROVIDER=ollama` or `openai`, each context is sent to the model with a short prompt: answer from the context only, as briefly as possible, or reply `NOT_IN_CONTEXT`. The API and evaluation then report the answer next to the retrieved context.

## 6. Swapping parts

| To try | Change |
| --- | --- |
| Dense embeddings | A new class with the same `search(query, k)` as `VectorIndex` |
| Neo4j or NetworkX | A new class with the same `retrieve()` and `to_dict()` as `KnowledgeGraph` |
| Your own documents | `RC_CORPUS_DIR`, `RC_EXTRACTOR=llm`, a new `questions.jsonl` |
