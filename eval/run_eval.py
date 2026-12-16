"""Run the comparison and write eval/results/latest.json and eval/results/report.md.

Usage (from the repository root):
    python eval/run_eval.py
    RC_PROVIDER=ollama RC_MODEL=llama3.1:8b python eval/run_eval.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from ragcompare.config import get_settings  # noqa: E402
from ragcompare.evaluate import run, to_markdown, write  # noqa: E402

if __name__ == "__main__":
    settings = get_settings()
    result = run(settings)
    write(result, settings.results_path)
    print(to_markdown(result))
