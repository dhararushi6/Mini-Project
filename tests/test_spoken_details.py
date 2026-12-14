from frontend.services.intake import spoken_case_details
from streamlit.testing.v1 import AppTest
from pathlib import Path

TEXT = "My name is Ananya Sharma on 12 October 2026 I paid Blue wave electronics 5000 for wireless headphones. I requested a refund."

def test_extract_spoken_case_fields():
    assert spoken_case_details(TEXT) == {"guided_name": "Ananya Sharma", "guided_opponent": "Blue wave electronics", "guided_date": "12 October 2026", "guided_amount": "5000", "guided_resolution": "Refund"}

def test_fill_description_preserves_existing_values():
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / "frontend/app.py", default_timeout=30)
    app.session_state["authenticated_user"] = "Test user"
    app.session_state["setup_complete"] = True
    app.session_state["navigation"] = "Guided help"
    app.run()
    app.text_input(key="guided_name").set_value("Existing name")
    app.text_area(key="guided_problem").set_value(TEXT)
    app.button(key="guided_fill_details").click().run()
    assert not app.exception
    assert app.text_input(key="guided_name").value == "Existing name"
    assert app.text_input(key="guided_date").value == "12 October 2026"
    assert app.text_input(key="guided_amount").value == "5000"
