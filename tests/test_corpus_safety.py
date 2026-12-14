import sys

import pytest

from backend.app.services.rag.models import LegalChunk
from scripts import build_consumer_corpus


def test_failed_refresh_preserves_existing_corpus(tmp_path, monkeypatch):
    output = tmp_path / "corpus.jsonl"
    output.write_text("existing corpus", encoding="utf-8")
    demo = tmp_path / "demo.jsonl"
    demo.write_text("demo", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["build", "--refresh-official", "--output", str(output), "--demo-corpus", str(demo)])

    def fail(_cache_dir):
        raise RuntimeError("source unavailable")

    monkeypatch.setattr(build_consumer_corpus, "extract_candidates", fail)
    with pytest.raises(SystemExit, match="existing output was not replaced"):
        build_consumer_corpus.main()
    assert output.read_text(encoding="utf-8") == "existing corpus"


def test_source_checksum_survives_index_metadata():
    chunk = LegalChunk(id="example", text="passage", source_title="Source",
                       source_url="https://example.gov.in/source.pdf", source_sha256="a" * 64)
    assert chunk.metadata()["source_sha256"] == "a" * 64


def test_unknown_source_type_is_not_assumed_to_be_a_quotation():
    from backend.app.services.rag.models import RetrievedPassage
    passage = RetrievedPassage(chunk_id="old", text="text", source_title="Source",
                               source_url="https://example.gov.in/source.pdf")
    assert passage.text_kind == "unknown"
