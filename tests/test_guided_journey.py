from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from frontend.pages.guided import make_draft


APP = Path(__file__).resolve().parents[1] / "frontend/app.py"


def guided_app(default_timeout=20):
    app = AppTest.from_file(APP, default_timeout=default_timeout)
    app.session_state["authenticated_user"] = "Test user"
    app.session_state["setup_complete"] = True
    app.session_state["navigation"] = "Guided help"
    return app.run()


def test_complaint_screen_can_start_guided_workflow_without_issue():
    app = guided_app(default_timeout=40)
    app.radio(key="navigation").set_value("Complaint Studio").run()
    assert not app.exception
    app.button(key="complaint_start_guided").click().run()
    assert app.session_state["navigation"] == "Guided help"
    assert app.session_state["guided_step"] == 0
    assert not app.exception


def test_draft_uses_user_statements_and_marks_missing_values():
    draft = make_draft({"issue": "Consumer", "problem": "My order did not arrive."}, [])
    assert "My order did not arrive." in draft
    assert "[Not provided" in draft
    assert "None selected" in draft


def test_category_must_be_selected_before_advancing():
    app = guided_app()
    app.text_area(key="guided_problem").set_value("My order did not arrive.")
    app.button(key="guided_review").click().run()
    assert app.session_state["guided_step"] == 0
    assert any("Choose the closest problem category" in item.value for item in app.warning)


def test_dropdowns_follow_category_and_accept_a_custom_outcome():
    app = guided_app()
    app.selectbox(key="issue_type").select("Consumer").run()
    app.selectbox(key="guided_situation_consumer").select("Order not delivered").run()
    app.selectbox(key="issue_type").select("Homebuyer / builder").run()
    assert "Delayed possession" in app.selectbox(key="guided_situation_housing").options
    app.selectbox(key="guided_situation_housing").select("Delayed possession").run()
    app.selectbox(key="guided_resolution").select("Other (type your own)").run()
    app.text_input(key="guided_custom_resolution").set_value("A written apology").run()
    app.text_area(key="guided_problem").set_value("Possession is delayed.")
    app.button(key="guided_review").click().run()
    assert app.session_state["guided_case"]["situation"] == "Delayed possession"
    assert app.session_state["guided_case"]["resolution"] == "A written apology"


def test_guided_flow_requires_review_then_consent_and_preserves_case_details():
    answer = {"answer": "Review the source [Source 1].", "citations": [{"label": "Act", "url": "https://www.indiacode.nic.in/", "text": "Example source"}], "missing_information": []}
    with patch("frontend.pages.guided.ask_rag", return_value=answer) as ask:
        app = guided_app()
        app.selectbox(key="issue_type").select("Consumer").run()
        app.selectbox(key="guided_situation_consumer").select("Order not delivered").run()
        app.text_area(key="guided_problem").set_value("My headphones were not delivered.")
        app.text_input(key="guided_name").set_value("Priya")
        app.text_input(key="guided_opponent").set_value("Example Store")
        app.selectbox(key="guided_resolution").select("Refund")
        app.button(key="guided_review").click().run()
        assert app.session_state["guided_step"] == 1
        assert app.session_state["guided_case"]["situation"] == "Order not delivered"
        app.button(key="guided_confirm_case").click().run()
        assert app.session_state["guided_step"] == 2
        app.button(key="guided_to_analysis").click().run()
        assert app.session_state["guided_step"] == 3
        assert not any(metric.label == "Indexed source passages returned" for metric in app.metric)
        app.button(key="guided_analyze").click().run()
        assert not ask.called
        app.checkbox(key="guided_analysis_consent").check().run()
        app.button(key="guided_analyze").click().run()
        assert ask.called
        assert next(metric.value for metric in app.metric if metric.label == "Indexed source passages returned") == "1"
        assert "My headphones were not delivered" in ask.call_args.args[0]
        app.button(key="guided_to_draft").click().run()
        assert app.session_state["guided_step"] == 4
        assert "Example Store" in app.session_state["guided_draft"]
        assert "Refund" in app.session_state["guided_draft"]
        assert "Order not delivered" in app.session_state["guided_draft"]
        assert not app.exception


def test_confirmed_document_facts_are_only_sent_after_selection():
    answer = {"answer": "Check the source [Source 1].", "citations": [], "missing_information": []}
    with patch("frontend.pages.guided.ask_rag", return_value=answer) as ask:
        app = guided_app()
        app.selectbox(key="issue_type").select("Consumer").run()
        app.text_area(key="guided_problem").set_value("My order did not arrive.")
        app.button(key="guided_review").click().run()
        app.button(key="guided_confirm_case").click().run()
        app.file_uploader(key="legal_document").upload("receipt.txt", b"Receipt\nCustomer: Priya\n").run()
        next(button for button in app.button if "Extract document text" in button.label).click().run()
        next(button for button in app.button if "Identify key facts" in button.label).click().run()
        next(box for box in app.checkbox if box.label == "Include Customer / complainant").check().run()
        next(button for button in app.button if "Confirm facts" in button.label).click().run()
        app.checkbox(key="guided_use_documents").check().run()
        app.button(key="guided_to_analysis").click().run()
        app.checkbox(key="guided_analysis_consent").check().run()
        app.button(key="guided_analyze").click().run()
        assert ask.call_args.args[2]["complainants"] == ["Priya"]
        assert not app.exception
