from frontend.services.evidence_review import missing_evidence_prompts, possible_conflicts


def test_conflicts_are_limited_to_comparable_fields():
    evidence = [
        {"field": "Seller / opposite party", "value": "Acme Ltd"},
        {"field": "Seller / opposite party", "value": "Other Ltd"},
        {"field": "Dates mentioned", "value": "01/01/2026"},
        {"field": "Dates mentioned", "value": "02/01/2026"},
    ]
    assert len(possible_conflicts(evidence)) == 1
    assert "Seller" in possible_conflicts(evidence)[0]


def test_missing_prompts_do_not_claim_documents_are_required():
    prompts = missing_evidence_prompts({"opponent": "", "date": "", "resolution": ""}, [])
    assert len(prompts) == 4
    assert "continue without" in prompts[-1]
