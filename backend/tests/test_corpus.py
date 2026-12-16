from ragcompare.corpus import load_corpus, split_sentences


def test_one_chunk_per_section(chunks):
    assert len(chunks) == 26
    assert {c.doc_id for c in chunks} >= {"01_sites", "03_people", "06_partners"}


def test_synthetic_note_is_not_indexed(chunks):
    assert not any("fictional research company" in c.text for c in chunks)


def test_chunk_keeps_title_and_section(chunks):
    lantern = next(c for c in chunks if c.section == "Project Lantern")
    assert lantern.title == "Projects"
    assert lantern.chunk_id.startswith("04_projects#")


def test_split_sentences():
    assert split_sentences("One. Two! Three?") == ["One.", "Two!", "Three?"]


def test_empty_dir_raises(tmp_path):
    import pytest

    with pytest.raises(ValueError):
        load_corpus(tmp_path)
