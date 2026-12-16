import pytest

from ragcompare.config import Settings
from ragcompare.corpus import load_corpus
from ragcompare.methods import Comparator


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings(provider="none", extractor="rules")


@pytest.fixture(scope="session")
def chunks(settings):
    return load_corpus(settings.corpus_dir)


@pytest.fixture(scope="session")
def comparator(settings, chunks) -> Comparator:
    return Comparator(settings, chunks)
