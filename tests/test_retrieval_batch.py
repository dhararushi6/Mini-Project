from scripts.evaluate_retrieval import search_batch
import json
from pathlib import Path


def test_listed_kannada_alternative_is_scoped_to_same_section():
    root = Path(__file__).resolve().parents[1]
    alternatives = json.loads((root / "data/evaluation/retrieval_alternatives.json").read_text(encoding="utf-8"))
    assert alternatives["rent-kn"] == ["rent-4-writing"]
    assert "rent-4-writing" not in alternatives.get("rent-applicability-kn", [])


def test_batch_groups_filters_preserves_order_and_skips_bad_sources():
    class Collection:
        def __init__(self):
            self.calls = []

        def query(self, query_texts, n_results, where, include):
            self.calls.append((query_texts, n_results, where))
            return {
                "ids": [["bad", query, "other"] for query in query_texts],
                "documents": [["text", "text", "text"] for _ in query_texts],
                "metadatas": [[{}, {"source_url": "a"}, {"source_url": "b"}] for _ in query_texts],
            }

    retriever = type("Retriever", (), {"collection": Collection()})()
    questions = [{"query": "a", "state": "Karnataka", "domain": "consumer"},
                 {"query": "b", "state": "Karnataka", "domain": "housing"},
                 {"query": "c", "state": "Karnataka", "domain": "consumer"}]
    assert search_batch(retriever, questions) == [["a", "other"], ["b", "other"], ["c", "other"]]
    assert len(retriever.collection.calls) == 2
    assert retriever.collection.calls[0][0] == ["a", "c"]
    assert retriever.collection.calls[0][1] == 12
