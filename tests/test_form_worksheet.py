import pytest
from pathlib import Path
from streamlit.testing.v1 import AppTest

from frontend.services.form_worksheet import build_worksheet


def workspace_app():
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / "frontend/app.py", default_timeout=20)
    app.session_state["authenticated_user"] = "Test user"
    app.session_state["setup_complete"] = True
    return app.run()


def test_worksheet_marks_unknowns_and_never_adds_a_declaration():
    text, missing = build_worksheet("N", {"complainant": "Asha", "facts": "Possession is delayed."})
    assert "Complainant name: Asha" in text
    assert "Respondent address" in missing
    assert "[not supplied" in text
    assert "not an official form" in text
    assert "I hereby declare" not in text


def test_worksheet_requires_explicit_form_choice():
    with pytest.raises(ValueError):
        build_worksheet("Not sure", {})


def test_homebuyer_screen_includes_worksheet_in_reviewable_draft():
    app = workspace_app()
    app.selectbox(key="issue_type").select("Homebuyer / builder").run()
    app.radio(key="navigation").set_value("Complaint Studio").run()
    app.selectbox(key="rera_form_choice").select("N").run()
    app.text_input(key="complaint_complainant_v2").set_value("Asha")
    app.text_input(key="complaint_respondent_v2").set_value("Example Builder")
    app.text_input(key="complaint_subject").set_value("Delayed possession")
    app.text_area(key="complaint_incident").set_value("The possession date passed.")
    next(button for button in app.button if "Generate complaint draft" in button.label).click().run()
    assert not app.exception
    assert "Form N preparation worksheet" in app.session_state["complaint_draft"]
    assert "[not supplied" in app.session_state["complaint_draft"]
