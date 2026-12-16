import pytest

from ragcompare.methods import METHODS, estimate_tokens


def test_estimate_tokens():
    assert estimate_tokens("abcd" * 10) == 10


@pytest.mark.parametrize("method", METHODS)
def test_every_method_returns_context(comparator, method):
    ctx = comparator.retrieve(method, "Who leads the Imaging Team?")
    assert ctx.items and "Ada Okafor" in ctx.text
    assert ctx.tokens > 0 and ctx.latency_ms >= 0


def test_graph_answers_a_three_hop_question_vector_misses(comparator):
    q = "In which city does Farid Haddad's team work?"
    assert "Denver" in comparator.retrieve("graph", q).text
    assert "Denver" not in comparator.retrieve("vector", q).text


def test_hybrid_contains_both_kinds(comparator):
    kinds = {i.kind for i in comparator.retrieve("hybrid", "What does Project Lantern study?").items}
    assert kinds == {"fact", "chunk"}


def test_unknown_method(comparator):
    with pytest.raises(ValueError):
        comparator.retrieve("magic", "x")
