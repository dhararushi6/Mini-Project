from pydantic import ValidationError
import pytest

from backend.app.services.rag.evaluation import citation_coverage, recall_at_k
from backend.app.services.rag.models import LegalChunk, RetrievedPassage
from backend.app.services.rag.service import LegalRAGService


def passage(chunk_id: str) -> RetrievedPassage:
    return RetrievedPassage(
        chunk_id=chunk_id,
        text="Official consumer-law text.",
        source_title="Consumer Protection Act, 2019",
        source_url="https://www.indiacode.nic.in/",
        act_name="Consumer Protection Act, 2019",
        section="Section 2",
        state="Karnataka",
        domain="consumer",
    )


def test_recall_at_k_finds_expected_passage() -> None:
    assert recall_at_k([passage("a"), passage("b")], "b", k=2) == 1.0


def test_citation_coverage_requires_a_valid_citation() -> None:
    assert citation_coverage("A source-linked answer [Source 1]", 1)
    assert not citation_coverage("A source-linked answer", 1)
    assert not citation_coverage("A source-linked answer [Source 9]", 1)


def test_empty_retrieval_abstains_without_calling_llm() -> None:
    class EmptyRetriever:
        def search(self, *args, **kwargs):
            return []

    def fail_if_called(prompt: str) -> str:
        raise AssertionError("LLM must not be called without retrieved evidence")

    result = LegalRAGService(EmptyRetriever(), fail_if_called).answer(
        "Can I complain?", state="Karnataka", domain="consumer"
    )
    assert not result.sufficient_evidence
    assert result.citations == []


def test_unsupported_citation_number_is_rejected() -> None:
    class OnePassageRetriever:
        def search(self, *args, **kwargs):
            return [passage("a")]

    result = LegalRAGService(
        OnePassageRetriever(), lambda prompt: "Claim. [Source 9]"
    ).answer("What can I do?", state="Karnataka", domain="consumer")
    assert not result.sufficient_evidence


def test_unicode_spacing_in_existing_citation_is_normalized() -> None:
    class OnePassageRetriever:
        def search(self, *args, **kwargs):
            return [passage("a")]

    result = LegalRAGService(
        OnePassageRetriever(), lambda prompt: "Claim. [Source\u202f1]"
    ).answer("What can I do?", state="Karnataka", domain="consumer")
    assert result.sufficient_evidence
    assert "[Source 1]" in result.answer


def test_invalid_marker_is_retried_without_fabricating_a_citation() -> None:
    class OnePassageRetriever:
        def search(self, *args, **kwargs):
            return [passage("a")]

    responses = iter(["Claim [Source 9]", "Claim [Source 1]"])
    result = LegalRAGService(OnePassageRetriever(), lambda prompt: next(responses)).answer(
        "What can I do?", state="Karnataka", domain="consumer"
    )
    assert result.sufficient_evidence
    assert result.answer == "Claim [Source 1]"


def test_kannada_answer_requires_a_valid_citation() -> None:
    class OnePassageRetriever:
        def search(self, *args, **kwargs):
            return [passage("a")]

    result = LegalRAGService(
        OnePassageRetriever(), lambda prompt: "ಕಾನೂನು ಮಾಹಿತಿ. [Source 1]"
    ).answer(
        "ಗ್ರಾಹಕರ ಹಕ್ಕುಗಳು ಯಾವುವು?",
        state="Karnataka",
        domain="consumer",
        language="kn",
    )
    assert result.language == "kn"
    assert result.sufficient_evidence


def test_chunk_rejects_non_official_source_domain() -> None:
    with pytest.raises(ValidationError):
        LegalChunk(
            id="bad",
            text="Unverified passage",
            source_title="Unverified",
            source_url="https://example.com/law",
            state="Karnataka",
            domain="consumer",
        )
