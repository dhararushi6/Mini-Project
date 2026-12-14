from datetime import date
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image
from streamlit.testing.v1 import AppTest

from backend.app.main import app
from backend.app.services.deadlines import consumer_anniversary
from backend.app.services.document_intelligence.extractor import extract_document
from backend.app.services.document_intelligence.facts import extract_facts
from backend.app.services.rag.models import RetrievedPassage


def workspace_app():
    at = AppTest.from_file(Path(__file__).resolve().parents[1] / "frontend/app.py", default_timeout=20)
    at.session_state["authenticated_user"] = "Test user"
    at.session_state["setup_complete"] = True
    return at.run()


def test_deadline_guard_requires_confirmation_and_handles_leap_day():
    today = date(2025, 1, 1)
    assert consumer_anniversary(date(2024, 2, 29), confirmed=False, today=today)["anniversary"] is None
    assert consumer_anniversary(date(2026, 1, 1), confirmed=True, today=today)["anniversary"] is None
    result = consumer_anniversary(date(2024, 2, 29), confirmed=True, today=today)
    assert result["anniversary"] == date(2026, 2, 28)
    assert "not a verified last filing date" in result["reason"]
    stale = consumer_anniversary(date(2026, 1, 1), confirmed=True, today=date(2028, 1, 1))
    assert stale["anniversary"] is None
    assert "fresh" in stale["reason"]


def test_scanned_image_to_page_linked_candidate():
    buf = BytesIO()
    Image.new("RGB", (20, 20), "white").save(buf, format="PNG")
    with patch("backend.app.services.document_intelligence.extractor._run_ocr", return_value="Customer: Priya\nReceipt date: 01/01/2025"):
        document = extract_document("receipt.png", buf.getvalue())
    candidates = extract_facts(document["text"], document["pages"])
    assert next(f for f in candidates if f["field"] == "Customer / complainant")["source_page"] == 1


def test_regional_labelled_names_are_candidates_with_source_page():
    for text, name in [("ग्राहक: प्रिया", "प्रिया"), ("ಗ್ರಾಹಕ: ಪ್ರಿಯಾ", "ಪ್ರಿಯಾ")]:
        facts = extract_facts(text, [{"page_number": 1, "text": text}])
        customer = next(f for f in facts if f["field"] == "Customer / complainant")
        assert customer["value"] == name
        assert customer["source_page"] == 1


def test_answer_api_returns_evidence_and_back_translation():
    passage = RetrievedPassage(chunk_id="a", text="Official passage", source_title="Act",
                               source_url="https://www.indiacode.nic.in/", section="Section 1")

    class Retriever:
        def search(self, *args, **kwargs):
            return [passage]

        def similarity(self, left, right):
            assert left == "Official passage"
            return 0.5

    with patch("backend.app.api.rag.get_retriever", return_value=Retriever()), \
         patch("backend.app.api.rag._groq_generate", side_effect=["उत्तर [Source 1]", "Answer [Source 1]"]):
        result = TestClient(app).post("/rag/answer", json={"question": "क्या अधिकार है?", "language": "hi", "request_back_translation": True})
    assert result.status_code == 200
    data = result.json()
    assert data["citations"][0]["text"] == "Official passage"
    assert data["back_translation"] == "Answer [Source 1]"
    assert data["meaning_review_status"] == "human_review_required"
    assert data["meaning_similarity"] == 0.5


def test_streamlit_assistant_displays_answer_and_source_without_sending_facts_by_default():
    result = {"answer": "Example answer [Source 1]", "citations": [{"label": "Act section", "url": "https://www.indiacode.nic.in/", "text": "Example passage"}], "safety_notice": "Review this.", "missing_information": []}
    with patch("frontend.pages.assistant.ask_rag", return_value=result) as ask, \
         patch("frontend.pages.assistant.read_answer") as speech:
        at = workspace_app()
        at.selectbox(key="issue_type").select("Consumer").run()
        at.radio(key="navigation").set_value("Legal Assistant").run()
        at.text_area(key="legal_question").set_value("What is a complaint?").run()
        next(button for button in at.button if "Explore legal" in button.label).click().run()
    assert not at.exception
    assert ask.call_args.args[2] == {}
    speech.assert_called_with(result["answer"], "English", key="assistant_speech")
    assert any(link.url == "https://www.indiacode.nic.in/" for link in at.link_button)


def test_streamlit_document_review_passes_only_selected_fact_to_draft_state():
    at = workspace_app()
    at.radio(key="navigation").set_value("Document Intelligence").run()
    at.file_uploader(key="legal_document").upload("receipt.txt", b"Receipt\nCustomer: Priya\nSeller: Example Store\n").run()
    next(button for button in at.button if "Extract document text" in button.label).click().run()
    next(button for button in at.button if "Identify key facts" in button.label).click().run()
    next(box for box in at.checkbox if box.label == "Include Customer / complainant").check().run()
    next(button for button in at.button if "Confirm facts" in button.label).click().run()
    assert not at.exception
    assert at.session_state["confirmed_facts"] == {"complainants": ["Priya"]}
    assert at.session_state["confirmed_evidence"][0]["source_page"] is None


def test_streamlit_deadline_screen_requires_user_confirmation():
    at = workspace_app()
    at.selectbox(key="issue_type").select("Consumer").run()
    at.radio(key="navigation").set_value("Deadline Guard").run()
    at.date_input(key="deadline_trigger").set_value(date(2024, 2, 29)).run()
    assert not at.metric
    at.checkbox(key="deadline_confirmed").check().run()
    assert not at.exception
    assert at.metric[0].value == "2026-02-28"
