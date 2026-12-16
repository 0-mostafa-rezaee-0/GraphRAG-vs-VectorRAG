from fastapi.testclient import TestClient

from ragcompare.api import app

client = TestClient(app)


def test_health():
    body = client.get("/health").json()
    assert body["status"] == "ok" and body["graph_edges"] == 32


def test_compare_returns_all_methods():
    body = client.post("/compare", json={"question": "Who leads the team based at Summit Office?"}).json()
    assert [r["method"] for r in body["results"]] == ["vector", "graph", "hybrid"]
    graph = body["results"][1]
    assert "Chen Wei" in " ".join(i["text"] for i in graph["items"])
    assert graph["answer"] is None


def test_compare_validates_input():
    assert client.post("/compare", json={"question": ""}).status_code == 422


def test_graph_and_questions():
    assert len(client.get("/graph").json()["edges"]) == 32
    assert len(client.get("/questions").json()) == 26


def test_eval_results():
    assert client.get("/eval/results").status_code == 200


def test_eval_results_computed_live_when_no_saved_run(monkeypatch, tmp_path):
    from ragcompare import api

    monkeypatch.setenv("RC_RESULTS_PATH", str(tmp_path / "missing.json"))
    api._live_results.cache_clear()
    data = TestClient(api.app).get("/eval/results").json()
    assert set(data["summary"]) == {"vector", "graph", "hybrid"}
    assert data["summary"]["hybrid"]["all"]["answer_recall"] == 1.0
