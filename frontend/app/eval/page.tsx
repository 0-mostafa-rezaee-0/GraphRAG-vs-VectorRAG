import { getEvalResults, type EvalResult, type Method } from "@/lib/api";

export const dynamic = "force-dynamic";

const METHODS: Method[] = ["vector", "graph", "hybrid"];
const CATEGORIES = ["single_hop", "multi_hop", "aggregation", "descriptive", "all"];
const pct = (x: number | null) => (x === null ? "n/a" : `${Math.round(x * 100)}%`);

export default async function EvalPage() {
  let result: EvalResult | null = null;
  let error = "";
  try {
    result = await getEvalResults();
  } catch (e) {
    error = e instanceof Error ? e.message : String(e);
  }
  if (!result) return <p className="error">Could not load results: {error}</p>;

  const questions = Array.from(new Set(result.rows.map((r) => r.id)));
  return (
    <>
      <h1>Evaluation</h1>
      <p className="muted small">
        Run {result.run_at} · {result.index.graph_nodes} graph nodes, {result.index.graph_edges} edges ·{" "}
        {result.index.chunks} chunks · provider {String(result.config.provider)}
      </p>
      <h2>Answer recall by question type</h2>
      <p className="muted small">Share of questions where every gold answer reached the model&apos;s context.</p>
      <table>
        <thead>
          <tr>
            <th>Method</th>
            {CATEGORIES.map((c) => (
              <th key={c}>{c.replace("_", " ")}</th>
            ))}
            <th>Mean tokens</th>
          </tr>
        </thead>
        <tbody>
          {METHODS.map((m) => (
            <tr key={m}>
              <td>{m}</td>
              {CATEGORIES.map((c) => (
                <td key={c}>{pct(result.summary[m][c].answer_recall)}</td>
              ))}
              <td>{result.summary[m].all.mean_tokens?.toFixed(0)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <h2 style={{ marginTop: 28 }}>Per question</h2>
      <table>
        <thead>
          <tr>
            <th>Question</th>
            {METHODS.map((m) => (
              <th key={m}>{m}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {questions.map((id) => {
            const rows = result.rows.filter((r) => r.id === id);
            return (
              <tr key={id}>
                <td>
                  <span className="kind">{rows[0].category.replace("_", " ")}</span>
                  {rows[0].question}
                </td>
                {METHODS.map((m) => {
                  const row = rows.find((r) => r.method === m);
                  return (
                    <td key={m} className={row?.answer_recall ? "hit" : "miss-text"}>
                      {row?.answer_recall ? "found" : "missed"}
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </>
  );
}
