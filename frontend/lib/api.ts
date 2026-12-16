// Typed client for the FastAPI backend.

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Method = "vector" | "graph" | "hybrid";

export type ContextItem = { kind: "chunk" | "fact"; text: string; source: string; score: number };

export type MethodResult = {
  method: Method;
  items: ContextItem[];
  entities: string[];
  latency_ms: number;
  tokens: number;
  answer: string | null;
};

export type CompareResponse = { question: string; provider: string; results: MethodResult[] };

export type Question = { id: string; category: string; question: string };

export type CategoryScore = {
  n: number;
  answer_recall: number | null;
  chain_recall: number | null;
  answer_accuracy: number | null;
  mean_tokens: number | null;
  median_latency_ms: number | null;
};

export type EvalRow = {
  id: string;
  category: string;
  question: string;
  method: Method;
  answer_recall: boolean;
  tokens: number;
};

export type EvalResult = {
  run_at: string;
  config: Record<string, string | number | null>;
  index: Record<string, number>;
  summary: Record<Method, Record<string, CategoryScore>>;
  rows: EvalRow[];
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { cache: "no-store", ...init });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const compare = (question: string) =>
  request<CompareResponse>("/compare", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

export const getQuestions = () => request<Question[]>("/questions");
export const getEvalResults = () => request<EvalResult>("/eval/results");

export type GraphEdge = { subject: string; relation: string; object: string; source: string; sentence: string };
export type GraphData = { nodes: { id: string; degree: number }[]; edges: GraphEdge[] };

export const getGraph = () => request<GraphData>("/graph");
export const factText = (e: GraphEdge) => `${e.subject} ${e.relation.replaceAll("_", " ")} ${e.object}.`;
