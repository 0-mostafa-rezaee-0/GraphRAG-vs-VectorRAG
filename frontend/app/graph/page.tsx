"use client";

import { useEffect, useMemo, useState } from "react";
import { compare, factText, getGraph, type GraphData } from "@/lib/api";

const W = 1100;
const H = 640;

type Point = { x: number; y: number };

// Small force-directed layout (no library): nodes repel, edges pull, a weak pull keeps the graph centred.
function layout(data: GraphData): Record<string, Point> {
  const ids = data.nodes.map((n) => n.id);
  const pos: Record<string, Point> = {};
  ids.forEach((id, i) => {
    const a = (2 * Math.PI * i) / ids.length;
    pos[id] = { x: W / 2 + 250 * Math.cos(a), y: H / 2 + 220 * Math.sin(a) };
  });
  const k = 90;
  for (let step = 0; step < 400; step++) {
    const force: Record<string, Point> = Object.fromEntries(ids.map((id) => [id, { x: 0, y: 0 }]));
    for (let i = 0; i < ids.length; i++) {
      for (let j = i + 1; j < ids.length; j++) {
        const a = pos[ids[i]], b = pos[ids[j]];
        const dx = a.x - b.x, dy = a.y - b.y;
        const d = Math.max(Math.hypot(dx, dy), 1);
        const f = (k * k) / d;
        force[ids[i]].x += (dx / d) * f; force[ids[i]].y += (dy / d) * f;
        force[ids[j]].x -= (dx / d) * f; force[ids[j]].y -= (dy / d) * f;
      }
    }
    for (const e of data.edges) {
      const a = pos[e.subject], b = pos[e.object];
      const dx = a.x - b.x, dy = a.y - b.y;
      const d = Math.max(Math.hypot(dx, dy), 1);
      const f = (d * d) / k;
      force[e.subject].x -= (dx / d) * f; force[e.subject].y -= (dy / d) * f;
      force[e.object].x += (dx / d) * f; force[e.object].y += (dy / d) * f;
    }
    const t = 12 * (1 - step / 400) + 0.5;
    for (const id of ids) {
      const f = force[id];
      f.x += (W / 2 - pos[id].x) * 0.1; f.y += (H / 2 - pos[id].y) * 0.1;
      const m = Math.max(Math.hypot(f.x, f.y), 1);
      pos[id].x += (f.x / m) * Math.min(m, t);
      pos[id].y += (f.y / m) * Math.min(m, t);
    }
  }
  // Fit the result into the drawing area.
  const xs = ids.map((id) => pos[id].x), ys = ids.map((id) => pos[id].y);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  for (const id of ids) {
    pos[id] = {
      x: 90 + ((pos[id].x - x0) / Math.max(x1 - x0, 1)) * (W - 180),
      y: 40 + ((pos[id].y - y0) / Math.max(y1 - y0, 1)) * (H - 70),
    };
  }
  return pos;
}

export default function GraphPage() {
  const [data, setData] = useState<GraphData | null>(null);
  const [error, setError] = useState("");
  const [question, setQuestion] = useState("Which company makes the scanner used by the project that Project Beacon depends on?");
  const [used, setUsed] = useState<Set<string>>(new Set());
  const [seeds, setSeeds] = useState<string[]>([]);

  useEffect(() => {
    getGraph().then(setData).catch((e) => setError(String(e)));
  }, []);
  const pos = useMemo(() => (data ? layout(data) : {}), [data]);

  async function walk() {
    try {
      const res = await compare(question);
      const graph = res.results.find((r) => r.method === "graph");
      setUsed(new Set(graph?.items.map((i) => i.text) ?? []));
      setSeeds(graph?.entities ?? []);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  if (error) return <p className="error">{error}</p>;
  if (!data) return <p className="muted">Loading graph...</p>;

  return (
    <>
      <h1>The knowledge graph</h1>
      <p className="muted">
        {data.nodes.length} entities and {data.edges.length} relations extracted from the corpus. Ask a question to
        highlight the facts the graph walk hands to the model; the starting entities are outlined.
      </p>
      <form
        className="ask"
        onSubmit={(e) => {
          e.preventDefault();
          walk();
        }}
      >
        <input value={question} onChange={(e) => setQuestion(e.target.value)} aria-label="Question" />
        <button>Walk</button>
      </form>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", background: "#fff", border: "1px solid var(--line)", borderRadius: 10 }}>
        {data.edges.map((e, i) => {
          const a = pos[e.subject], b = pos[e.object];
          const on = used.has(factText(e));
          return (
            <g key={i}>
              <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={on ? "var(--accent)" : "#d0d0cc"} strokeWidth={on ? 2.5 : 1} />
              {on && (
                <text x={(a.x + b.x) / 2} y={(a.y + b.y) / 2 - 4} fontSize={10} textAnchor="middle" fill="var(--accent)">
                  {e.relation.replaceAll("_", " ")}
                </text>
              )}
            </g>
          );
        })}
        {data.nodes.map((n) => {
          const p = pos[n.id];
          const seed = seeds.includes(n.id);
          return (
            <g key={n.id}>
              <title>{`${n.id} (${n.degree} relations)`}</title>
              <circle cx={p.x} cy={p.y} r={5 + n.degree} fill={seed ? "var(--ok)" : "#8aa4e8"} stroke={seed ? "#111" : "none"} strokeWidth={2} />
              <text x={p.x} y={p.y - 9 - n.degree} fontSize={11} textAnchor="middle" fill="var(--fg)">
                {n.id}
              </text>
            </g>
          );
        })}
      </svg>
    </>
  );
}
