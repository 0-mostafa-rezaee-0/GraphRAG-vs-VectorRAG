# api/

The entry point Vercel uses to run the backend as a Python function.

| File | What it does |
| --- | --- |
| `index.py` | Adds `backend/` to the import path and exposes the FastAPI `app` from `ragcompare.api`. |

The live API runs with the default settings: rule-based triple extraction and no language model, so it needs no API key. Vercel installs the packages listed in the root `requirements.txt`.

For local development you don't need this folder; run `uvicorn ragcompare.api:app --app-dir backend` as the root README shows.
