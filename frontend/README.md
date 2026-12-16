<h1 align="center">Frontend</h1>

# 1. Purpose

A small Next.js app that makes the comparison visible: ask one question and see, side by side, what each retrieval method would hand a language model.

# 2. Contents

| Path | What it is |
| --- | --- |
| [`app/`](app/) | Pages: compare (home), graph view, evaluation table |
| [`lib/`](lib/) | Typed client for the FastAPI backend |
| `package.json` | Next.js 16, React 19, TypeScript; no UI or chart libraries |
| `.env.example` | `NEXT_PUBLIC_API_URL`, the backend address |

# 3. Usage

```bash
cp .env.example .env.local
npm install
npm run dev          # http://localhost:3000 (backend on :8000)
npm run typecheck
npm run build
```
