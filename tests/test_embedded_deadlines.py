from datetime import date
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


APP = Path(__file__).resolve().parents[1] / "frontend/app.py"


class FixedDate(date):
    @classmethod
    def today(cls):
        return cls(2026, 12, 13)


def workspace_app(page="Overview"):
    app = AppTest.from_file(APP, default_timeout=40)
    app.session_state["authenticated_user"] = "Test user"
    app.session_state["setup_complete"] = True
    app.session_state["navigation"] = page
    return app.run()


def test_document_and_assistant_deadline_dates_are_independent():
    with patch("frontend.pages.deadlines.date", FixedDate):
        app = workspace_app("Document Intelligence")
        assert any("Choose an issue type" in info.value for info in app.info)
        app.selectbox(key="issue_type").select("Consumer").run()
        app.file_uploader(key="legal_document").upload(
            "receipt.txt", b"Receipt\nCustomer: Priya\nReceipt date: 29/02/2024\n"
        ).run()
        next(button for button in app.button if "Extract document text" in button.label).click().run()
        app.selectbox(key="document_document_date_choice").select(
            ('Review this document date', date(2024, 2, 29), 1, 'Receipt date: 29/02/2024')
        ).run()
        assert app.date_input(key="document_deadline_date").value == date(2024, 2, 29)
        assert any("Date passed" in item.value for item in app.error)
        app.date_input(key="document_deadline_date").set_value(date(2027, 2, 1)).run()
        assert any("50 days remaining" in item.value for item in app.success)

        app.radio(key="navigation").set_value("Legal Assistant").run()
        assert app.selectbox(key="assistant_document_date_choice")
        assert app.date_input(key="assistant_deadline_date").value is None
        assert not app.exception


def test_guided_deadline_guard_only_sees_document_pages_selected_for_the_case():
    with patch("frontend.pages.deadlines.date", FixedDate):
        app = workspace_app("Guided help")
        app.selectbox(key="issue_type").select("Consumer").run()
        app.text_area(key="guided_problem").set_value("My order did not arrive.")
        app.button(key="guided_review").click().run()
        app.button(key="guided_confirm_case").click().run()
        app.file_uploader(key="legal_document").upload(
            "receipt.txt", b"Receipt\nCustomer: Priya\nReceipt date: 29/02/2024\n"
        ).run()
        next(button for button in app.button if "Extract document text" in button.label).click().run()
        next(button for button in app.button if "Identify key facts" in button.label).click().run()
        next(box for box in app.checkbox if box.label == "Include Customer / complainant").check().run()
        next(button for button in app.button if "Confirm facts" in button.label).click().run()

        app.button(key="guided_to_analysis").click().run()
        assert app.session_state["guided_document_pages"] == []
        assert not any(item.key == "guided_document_date_choice" for item in app.selectbox)

        app.button(key="guided_back_documents").click().run()
        app.checkbox(key="guided_use_documents").check().run()
        app.button(key="guided_to_analysis").click().run()
        assert app.session_state["guided_document_pages"]
        assert app.selectbox(key="guided_document_date_choice")
        assert app.date_input(key="guided_deadline_date").value is None
        assert not app.exception
