from streamlit.testing.v1 import AppTest


def test_consumer_submission_names_selected_documents_and_official_options():
    page = AppTest.from_string('''
from frontend.components.submission import show_submission_guidance
show_submission_guidance("Consumer", [{"filename": "receipt.pdf"}, {"filename": "receipt.pdf"}])
''').run()
    assert not page.exception
    assert any(link.url == "https://e-jagriti.gov.in/" for link in page.link_button)
    assert sum("receipt.pdf" in item.value for item in page.markdown) == 1
    assert any("not attached automatically" in item.value for item in page.caption)


def test_rental_route_does_not_claim_a_specific_court():
    page = AppTest.from_string('''
from frontend.components.submission import show_submission_guidance
show_submission_guidance("Tenant / rental", [])
''').run()
    assert not page.exception
    assert any("depends on the property" in item.value for item in page.markdown)
