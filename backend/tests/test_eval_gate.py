"""Quality gate: CI fails if a change breaks the pattern the project reports.

The thresholds are below today's numbers, so normal tuning passes, but a regression
(for example, the graph walk losing multi-hop recall) turns the build red.
"""

import json

from ragcompare.evaluate import contains_all, run, to_markdown, write


def test_contains_all():
    assert contains_all("Porto and Denver", ["porto", "Denver"])
    assert not contains_all("Porto", ["Porto", "Denver"])


def test_comparison_pattern_holds(settings, comparator):
    s = run(settings, comparator)["summary"]
    assert s["graph"]["multi_hop"]["answer_recall"] >= 0.9
    assert s["vector"]["multi_hop"]["answer_recall"] <= 0.5
    assert s["vector"]["descriptive"]["answer_recall"] >= 0.8
    assert s["hybrid"]["all"]["answer_recall"] >= 0.9
    assert s["vector"]["single_hop"]["answer_recall"] >= 0.8


def test_report_is_written(settings, comparator, tmp_path):
    result = run(settings, comparator)
    write(result, tmp_path / "latest.json")
    assert json.loads((tmp_path / "latest.json").read_text())["config"]["provider"] == "none"
    assert "| hybrid |" in (tmp_path / "report.md").read_text()
    assert "Multi-hop" in to_markdown(result)


class FakeChat:
    name = "fake"

    def complete(self, system: str, user: str) -> str:
        return user.split("Context:\n", 1)[1][:200]


def test_model_scoring_path(settings, comparator):
    result = run(settings, comparator, chat=FakeChat())
    assert all("answer_correct" in r for r in result["rows"])
    assert result["summary"]["hybrid"]["all"]["answer_accuracy"] is not None
