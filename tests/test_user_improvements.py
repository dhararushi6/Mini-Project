from io import BytesIO
from datetime import date
from docx import Document
from frontend.services.deadline_candidates import document_dates
from frontend.services.draft_export import draft_docx
from frontend.components.speech import speech_text


def test_document_dates_keep_context_and_ignore_invalid_dates():
    dates = document_dates([{"page_number": 2, "text": "Promised: 22/11/2026\nInvalid: 31/02/2026"}])
    assert dates == [(date(2026, 11, 22), 2, "Promised: 22/11/2026")]


def test_docx_preserves_user_text():
    doc = Document(BytesIO(draft_docx("Priya\n₹2,500")))
    assert [p.text for p in doc.paragraphs] == ["Priya", "₹2,500"]


def test_speech_removes_markup_without_truncating_answer():
    assert speech_text("**Next step** [Source 1]\n- Keep the receipt.") == "Next step \nKeep the receipt."
