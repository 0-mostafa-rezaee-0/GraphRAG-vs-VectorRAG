from ragcompare.extract import Triple
from ragcompare.graph import KnowledgeGraph


def make_graph() -> KnowledgeGraph:
    t = lambda s, r, o: Triple(s, r, o, "doc#1", "")  # noqa: E731
    return KnowledgeGraph(
        [
            t("Ada Okafor", "leads", "Imaging Team"),
            t("Imaging Team", "based_at", "Riverside Lab"),
            t("Riverside Lab", "located_in", "Porto"),
            t("Ada Okafor", "leads", "Imaging Team"),  # duplicate is dropped
        ]
    )


def test_duplicates_are_dropped():
    assert len(make_graph().triples) == 3


def test_link_entities_prefers_longest_names():
    g = make_graph()
    assert g.link_entities("Where does the Imaging Team work?") == ["Imaging Team"]
    assert g.link_entities("nothing here") == []


def test_walk_reaches_three_hops():
    seeds, facts = make_graph().retrieve("In which city does the team led by Ada Okafor work?", max_hops=3)
    assert seeds == ["Ada Okafor"]
    assert "Porto" in {f.triple.object for f in facts}


def test_hop_limit_is_respected():
    _, facts = make_graph().retrieve("Ada Okafor", max_hops=1)
    assert {f.triple.relation for f in facts} == {"leads"}


def test_fallback_without_entities_uses_relation_words(comparator):
    seeds, facts = comparator.graph.retrieve("Which projects depend on another project?")
    assert seeds == []
    assert {f.triple.relation for f in facts[:2]} == {"depends_on"}
