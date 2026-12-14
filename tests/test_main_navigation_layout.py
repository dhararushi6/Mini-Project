from pathlib import Path

from streamlit.testing.v1 import AppTest


APP = Path(__file__).resolve().parents[1] / "frontend/app.py"


def workspace_app():
    app = AppTest.from_file(APP, default_timeout=40)
    app.session_state["authenticated_user"] = "Test user"
    app.session_state["setup_complete"] = True
    return app.run()


def test_main_page_controls_update_the_sidebar_summary():
    app = workspace_app()

    assert app.main.radio(key="navigation").value == "Overview"
    assert app.main.selectbox(key="app_language").value == "English"
    assert app.main.selectbox(key="issue_type").value is None
    assert app.sidebar.radio(key="sidebar_navigation").value == "Overview"
    assert not app.sidebar.selectbox

    app.main.selectbox(key="issue_type").select("Consumer").run()
    assert any(item.value == "Issue type: Consumer" for item in app.sidebar.caption)

    app.main.radio(key="navigation").set_value("Legal Assistant").run()
    assert app.sidebar.radio(key="sidebar_navigation").value == "Legal Assistant"
    assert app.main.selectbox(key="issue_type").value == "Consumer"

    app.sidebar.radio(key="sidebar_navigation").set_value("Deadline Guard").run()
    assert app.main.radio(key="navigation").value == "Deadline Guard"
    assert app.main.selectbox(key="issue_type").value == "Consumer"

    app.main.selectbox(key="app_language").select("Hindi").run()
    assert app.session_state["navigation"] == "Deadline Guard"
    assert app.sidebar.radio(key="sidebar_navigation").value == "Deadline Guard"
    assert app.session_state["issue_type"] == "Consumer"
    assert any("भाषा: Hindi" in item.value for item in app.sidebar.caption)
    assert not app.exception


def test_sidebar_tracks_guided_progress_and_preserves_it_across_workspaces():
    app = workspace_app()
    app.main.selectbox(key="issue_type").select("Consumer").run()
    app.main.radio(key="navigation").set_value("Guided help").run()

    assert app.main.selectbox(key="issue_type").value == "Consumer"
    assert app.sidebar.progress[0].text == "Step 1 of 5"

    app.main.text_area(key="guided_problem").set_value("My order was not delivered.")
    app.main.button(key="guided_review").click().run()
    assert app.sidebar.progress[0].text == "Step 2 of 5"
    assert app.sidebar.progress[0].value == 40

    app.main.radio(key="navigation").set_value("Document Intelligence").run()
    assert app.sidebar.progress[0].text == "Step 2 of 5"
    app.main.radio(key="navigation").set_value("Guided help").run()
    assert app.session_state["guided_step"] == 1
    assert any("Review your problem" in item.value for item in app.sidebar.caption)
    assert not app.exception
