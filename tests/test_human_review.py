import pytest

from backend.app.services.rag.human_review import summarize_reviews


def test_review_summary_excludes_unassessed_labels():
    result = summarize_reviews('\n'.join([
        '{"id":"a","reviewer":"r1","language":"en","claim_supported":true,"meaning_preserved":null}',
        '{"id":"b","reviewer":"r1","language":"kn","claim_supported":false,"meaning_preserved":true}',
    ]))
    assert result["claim_supported"] == {"positive": 1, "assessed": 2}
    assert result["meaning_preserved"] == {"positive": 1, "assessed": 1}


def test_review_summary_rejects_fabricated_or_ambiguous_labels():
    with pytest.raises(ValueError):
        summarize_reviews('{"id":"a","reviewer":"r1","language":"en","claim_supported":"yes","meaning_preserved":null}')
