"use client";

import { useEffect, useState } from "react";
import { compare, getQuestions, type CompareResponse, type Question } from "@/lib/api";

const LABELS: Record<string, string> = {
  vector: "Vector RAG: top chunks by cosine similarity",
  graph: "Graph RAG: facts from a walk over the knowledge graph",
  hybrid: "Hybrid: graph facts plus two chunks",
};

export default function ComparePage() {
  const [question, setQuestion] = useState("In which city does Farid Haddad's team work?");
  const [examples, setExamples] = useState<Question[]>([]);
  const [data, setData] = useState<CompareResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getQuestions()
      .then((qs) => setExamples(qs.filter((_, i) => i % 4 === 0)))
      .catch(() => setExamples([]));
  }, []);

  async function run(q: string) {
    setQuestion(q);
    setLoading(true);
    setError("");
    try {
      setData(await compare(q));
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <h1>Same question, three retrievers</h1>
      <p className="muted">
        See exactly what each method would hand a language model. Questions that chain facts across documents
        (multi-hop) are where graphs help; descriptive questions are where they don&apos;t.
      </p>
      <form
        className="ask"
        onSubmit={(e) => {
          e.preventDefault();
          run(question);
        }}
      >
        <input value={question} onChange={(e) => setQuestion(e.target.value)} aria-label="Question" />
        <button disabled={loading || question.trim().length < 3}>{loading ? "Comparing..." : "Compare"}</button>
      </form>
      <div className="examples">
        {examples.map((q) => (
          <button key={q.id} className="chip" onClick={() => run(q.question)} title={q.category}>
            {q.question}
          </button>
        ))}
      </div>
      {error && <p className="error">{error}</p>}
      {data && (
        <div className="columns">
          {data.results.map((r) => (
            <section key={r.method} className="column">
              <h2>{r.method}</h2>
              <div className="muted small">{LABELS[r.method]}</div>
              <div className="small" style={{ marginTop: 6 }}>
                {r.tokens} context tokens · {r.latency_ms.toFixed(2)} ms
                {r.entities.length > 0 && <> · start: {r.entities.join(", ")}</>}
              </div>
              {r.answer && (
                <p>
                  <b>Answer:</b> {r.answer}
                </p>
              )}
              <ul>
                {r.items.map((item, i) => (
                  <li key={i}>
                    <span className="kind">{item.kind}</span>
                    {item.text} <span className="muted small">({item.source})</span>
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      )}
    </>
  );
}
