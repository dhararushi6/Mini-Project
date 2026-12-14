import json
from io import BytesIO
from pathlib import Path
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

from backend.app.main import app
from backend.app.services.rag.models import RetrievedPassage
from frontend.pages.assistant import ask_rag

APP = Path(__file__).resolve().parents[1] / "frontend/app.py"


def test_stream_shows_checked_answer_while_translation_retries():
    passage = RetrievedPassage(chunk_id="a", text="Official text", source_title="Act",
                               source_url="https://www.indiacode.nic.in/")
    retriever = Mock()
    retriever.search.return_value = [passage]
    retriever.similarity.return_value = 0.5
    with patch("backend.app.api.rag.get_retriever", return_value=retriever), \
         patch("backend.app.api.rag._groq_generate", side_effect=["उत्तर [Source 1]", RuntimeError("temporary"), "Answer [Source 1]"]):
        response = TestClient(app).post("/rag/answer/stream", json={
            "question": "क्या अधिकार है?", "language": "hi", "request_back_translation": True,
        })
    assert response.status_code == 200
    events = [json.loads(line) for line in response.text.splitlines()]
    assert [event["stage"] for event in events] == [
        "loading", "retrieving", "generating", "translating", "retrying_translation", "complete",
    ]
    assert events[3]["answer"]["answer"] == "उत्तर [Source 1]"
    assert events[3]["answer"]["back_translation"] is None
    assert events[-1]["answer"]["back_translation"] == "Answer [Source 1]"
    assert events[-1]["answer"]["meaning_review_status"] == "human_review_required"
    retriever.search.assert_called_once()


def test_stream_does_not_preview_invalid_citations():
    passage = RetrievedPassage(chunk_id="a", text="Official text", source_title="Act",
                               source_url="https://www.indiacode.nic.in/")
    retriever = Mock()
    retriever.search.return_value = [passage]
    with patch("backend.app.api.rag.get_retriever", return_value=retriever), \
         patch("backend.app.api.rag._groq_generate", return_value="Unsupported [Source 9]"):
        response = TestClient(app).post("/rag/answer/stream", json={
            "question": "क्या अधिकार है?", "language": "hi", "request_back_translation": True,
        })
    events = [json.loads(line) for line in response.text.splitlines()]
    assert "translating" not in [event["stage"] for event in events]
    assert events[-1]["answer"]["sufficient_evidence"] is False


def test_frontend_reads_progress_and_final_answer_from_same_request():
    events = [
        {"stage": "generating"},
        {"stage": "translating", "answer": {"answer": "उत्तर [Source 1]"}},
        {"stage": "complete", "answer": {"answer": "उत्तर [Source 1]", "back_translation": "Answer"}},
    ]
    response = BytesIO(("\n".join(json.dumps(event) for event in events) + "\n").encode())
    seen = []
    with patch("frontend.pages.assistant.urlopen", return_value=response) as request:
        result = ask_rag("क्या करें?", "Hindi", {}, back_translate=True, on_progress=seen.append)
    assert result["back_translation"] == "Answer"
    assert seen == events
    assert json.loads(request.call_args.args[0].data)["request_back_translation"] is True
    assert request.call_count == 1


def test_guided_help_offers_back_translation_and_displays_result():
    answer = {"answer": "उत्तर [Source 1]", "back_translation": "Answer [Source 1]",
              "citations": [], "missing_information": [], "meaning_review_status": "human_review_required"}
    page = AppTest.from_file(APP, default_timeout=20)
    page.session_state["authenticated_user"] = "Test user"
    page.session_state["setup_complete"] = True
    page.session_state["navigation"] = "Guided help"
    page.session_state["app_language"] = "Hindi"
    page.session_state["issue_type"] = "Consumer"
    page.session_state["guided_step"] = 3
    page.session_state["guided_case"] = {"issue": "Consumer", "problem": "Order not delivered"}
    with patch("frontend.pages.guided.ask_rag", return_value=answer) as ask, \
         patch("frontend.pages.guided.read_answer") as speech:
        page.run()
        page.checkbox(key="guided_analysis_consent").check()
        page.checkbox(key="guided_back_translate").check()
        page.button(key="guided_analyze").click().run()
    assert not page.exception
    assert ask.call_args.args[4] is True
    assert any("Answer [Source 1]" in text.value for text in page.markdown)
    speech.assert_called_with(answer["answer"], "Hindi", key="guided_speech")
