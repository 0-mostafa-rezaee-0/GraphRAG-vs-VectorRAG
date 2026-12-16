import httpx

from ragcompare.config import Settings
from ragcompare.corpus import Chunk
from ragcompare.extract import RELATIONS, LLMExtractor, RuleExtractor, parse_llm_triples


def test_rules_extract_every_relation(chunks):
    triples = [t for c in chunks for t in RuleExtractor().extract(c)]
    assert len(triples) == 32
    assert {t.relation for t in triples} == set(RELATIONS)


def test_leading_the_is_removed():
    chunk = Chunk("x#1", "x", "X", "S", "The Vireo Scanner is made by Marlow Instruments.")
    (t,) = RuleExtractor().extract(chunk)
    assert (t.subject, t.relation, t.object) == ("Vireo Scanner", "made_by", "Marlow Instruments")


def test_partner_pattern():
    chunk = Chunk("x#1", "x", "X", "S", "Kestrel Bio partners with St Brigid Hospital on Project Lantern.")
    (t,) = RuleExtractor().extract(chunk)
    assert (t.subject, t.object) == ("St Brigid Hospital", "Project Lantern")


def test_parse_llm_triples_filters_bad_items():
    chunk = Chunk("x#1", "x", "X", "S", "")
    raw = 'Sure! {"triples": [["Ada Okafor", "leads", "The Imaging Team"], ["a", "likes", "b"], ["only two", "x"]]}'
    triples = parse_llm_triples(raw, chunk)
    assert [(t.subject, t.relation, t.object) for t in triples] == [("Ada Okafor", "leads", "Imaging Team")]
    assert parse_llm_triples("not json", chunk) == []


def test_llm_extractor_with_fake_ollama():
    def handler(request: httpx.Request) -> httpx.Response:
        content = '{"triples": [["Chen Wei", "leads", "Data Platform Team"]]}'
        return httpx.Response(200, json={"message": {"content": content}})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    extractor = LLMExtractor(Settings(provider="ollama", extractor="llm"), client)
    (t,) = extractor.extract(Chunk("x#1", "x", "X", "Chen Wei", "Chen Wei leads the Data Platform Team."))
    assert t.relation == "leads" and t.source == "x#1"
