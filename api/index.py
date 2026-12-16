"""Vercel entry point: serves the FastAPI app from backend/ragcompare as a Python function.

Vercel finds `app` here. Locally you keep using `uvicorn ragcompare.api:app --app-dir backend`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from ragcompare.api import app  # noqa: E402,F401
