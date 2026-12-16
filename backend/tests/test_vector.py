from ragcompare.vector import VectorIndex, stem, tokenize


def test_tokenize_drops_stopwords_and_stems():
    assert tokenize("Which teams are based at the North Campus?") == ["team", "based", "north", "campu"]
    assert stem("sequencers") == "sequencer"


def test_vectors_are_unit_length(chunks):
    index = VectorIndex(chunks)
    for vec in index.vectors:
        assert abs(sum(v * v for v in vec.values()) - 1.0) < 1e-9


def test_search_finds_the_right_section(chunks):
    hits = VectorIndex(chunks).search("Where is Marlow Instruments headquartered?", k=1)
    assert hits[0].chunk.section == "Marlow Instruments"


def test_unknown_words_return_nothing(chunks):
    assert VectorIndex(chunks).search("zzzz qqqq") == []
