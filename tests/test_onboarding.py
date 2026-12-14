from pathlib import Path

from streamlit.testing.v1 import AppTest

from frontend.services import accounts


APP = Path(__file__).resolve().parents[1] / "frontend/app.py"


def test_registration_setup_and_sign_out(tmp_path, monkeypatch):
    monkeypatch.setenv("NYAYASETU_ACCOUNTS_DB", str(tmp_path / "accounts.sqlite3"))
    monkeypatch.setattr(accounts, "BCRYPT_ROUNDS", 4)
    app = AppTest.from_file(APP, default_timeout=40).run()

    assert any("Your legal journey starts here" in item.value for item in app.title)
    app.session_state["anonymous_draft"] = "previous session data"
    app.button(key="welcome_register").click().run()
    app.text_input(key="register_username").set_value("Asha")
    app.text_input(key="register_password").set_value("a secure password")
    app.text_input(key="register_confirmation").set_value("a secure password")
    app.button(key="register_submit").click().run()
    assert app.session_state["authenticated_user"] == "Asha"
    assert app.session_state.get("anonymous_draft") is None
    assert not app.session_state.get("register_password")
    assert not app.session_state.get("register_confirmation")
    assert any("Choose your language" in item.value for item in app.title)

    app.radio(key="setup_language").set_value("English").run()
    app.button(key="setup_language_next").click().run()
    app.radio(key="setup_category").set_value("Consumer").run()
    app.button(key="setup_category_next").click().run()
    app.radio(key="setup_workspace").set_value("Guided help").run()
    app.button(key="setup_workspace_open").click().run()

    assert app.session_state["navigation"] == "Guided help"
    assert app.session_state["issue_type"] == "Consumer"
    assert app.selectbox(key="issue_type").value == "Consumer"
    assert app.sidebar.progress[0].text == "Step 1 of 5"
    assert not app.exception

    app.text_area(key="guided_problem").set_value("This is private case information.").run()
    app.session_state["private_test_value"] = "unsaved work"
    app.button(key="workspace_sign_out").click().run()
    assert app.session_state.get("authenticated_user") is None
    assert app.session_state.get("private_test_value") is None
    assert not app.session_state.get("guided_problem")
    assert any("Your legal journey starts here" in item.value for item in app.title)

    app.button(key="welcome_signin").click().run()
    app.text_input(key="signin_username").set_value("asha")
    app.text_input(key="signin_password").set_value("wrong password")
    app.button(key="signin_submit").click().run()
    assert any("Incorrect username or password" in item.value for item in app.error)
    assert not app.session_state.get("signin_password")
    app.text_input(key="signin_username").set_value("asha")
    app.text_input(key="signin_password").set_value("a secure password")
    app.button(key="signin_submit").click().run()
    assert app.session_state["authenticated_user"] == "Asha"
    assert any("Choose your language" in item.value for item in app.title)
    assert not app.exception


def test_setup_allows_going_back_and_an_unsure_category():
    app = AppTest.from_file(APP, default_timeout=40)
    app.session_state["authenticated_user"] = "Test user"
    app.session_state["setup_stage"] = "language"
    app.run()
    assert app.button(key="setup_language_next").disabled

    app.radio(key="setup_language").set_value("Hindi").run()
    app.button(key="setup_language_next").click().run()
    assert app.button(key="setup_category_next").disabled
    app.radio(key="setup_category").set_value("Not sure yet").run()
    app.button(key="setup_category_next").click().run()
    app.button(key="setup_workspace_back").click().run()
    assert app.radio(key="setup_category").value == "Not sure yet"
    app.button(key="setup_category_next").click().run()
    app.radio(key="setup_workspace").set_value("Overview").run()
    app.button(key="setup_workspace_open").click().run()

    assert app.session_state["app_language"] == "Hindi"
    assert app.session_state["issue_type"] is None
    assert app.session_state["navigation"] == "Overview"
    assert not app.exception


def test_hindi_category_is_carried_into_guided_help():
    app = AppTest.from_file(APP, default_timeout=40)
    app.session_state["authenticated_user"] = "Test user"
    app.session_state["setup_stage"] = "language"
    app.run()
    app.radio(key="setup_language").set_value("Hindi").run()
    app.button(key="setup_language_next").click().run()
    app.radio(key="setup_category").set_value("Consumer").run()
    app.button(key="setup_category_next").click().run()
    app.radio(key="setup_workspace").set_value("Guided help").run()
    app.button(key="setup_workspace_open").click().run()

    assert app.session_state["app_language"] == "Hindi"
    assert app.session_state["issue_type"] == "Consumer"
    assert app.selectbox(key="issue_type").value == "Consumer"
    assert app.sidebar.progress[0].text == "चरण 1 / 5"
    assert not app.exception
