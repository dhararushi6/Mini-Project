"""Welcome, local sign-in, and the initial workspace setup."""

from __future__ import annotations

import os
import sqlite3

import streamlit as st

from frontend.components.navigation import NAVIGATION, navigation_labels
from frontend.pages.guided import ISSUES, gt
from frontend.services.accounts import AccountError, AccountStorageError, LoginLockedError, authenticate, create_account


NOT_SURE = "Not sure yet"
FLOW_TEXT = {
    "English": {
        "language": "Language", "category": "Category", "workspace": "Workspace",
        "progress": "Getting started", "account": "Account", "back": "← Back",
        "continue": "Continue →", "choose_category": "What kind of issue do you need help with?",
        "category_hint": "Choose the closest match. You can change it later.",
        "category_label": "Select a category", "choose_workspace": "How would you like to start?",
        "workspace_hint": "Choose a workspace. You can switch tools whenever you need to.",
        "workspace_label": "Select a workspace", "open_workspace": "Open workspace →",
        "signed_in": "Signed in as", "sign_out": "Sign out", "not_selected": "Not selected yet",
    },
    "Hindi": {
        "language": "भाषा", "category": "श्रेणी", "workspace": "कार्यक्षेत्र",
        "progress": "शुरू करने के चरण", "account": "खाता", "back": "← वापस",
        "continue": "आगे बढ़ें →", "choose_category": "आपको किस प्रकार की समस्या में सहायता चाहिए?",
        "category_hint": "सबसे नजदीकी विकल्प चुनें। आप इसे बाद में बदल सकते हैं।",
        "category_label": "श्रेणी चुनें", "choose_workspace": "आप कैसे शुरू करना चाहेंगे?",
        "workspace_hint": "कार्यक्षेत्र चुनें। आप बाद में दूसरा टूल चुन सकते हैं।",
        "workspace_label": "कार्यक्षेत्र चुनें", "open_workspace": "कार्यक्षेत्र खोलें →",
        "signed_in": "साइन इन", "sign_out": "साइन आउट", "not_selected": "अभी चयन नहीं किया",
    },
    "Kannada": {
        "language": "ಭಾಷೆ", "category": "ವರ್ಗ", "workspace": "ಕಾರ್ಯಕ್ಷೇತ್ರ",
        "progress": "ಪ್ರಾರಂಭದ ಹಂತಗಳು", "account": "ಖಾತೆ", "back": "← ಹಿಂದೆ",
        "continue": "ಮುಂದುವರಿಸಿ →", "choose_category": "ಯಾವ ರೀತಿಯ ಸಮಸ್ಯೆಗೆ ಸಹಾಯ ಬೇಕು?",
        "category_hint": "ಹತ್ತಿರದ ಆಯ್ಕೆಯನ್ನು ಆರಿಸಿ. ನಂತರ ಬದಲಾಯಿಸಬಹುದು.",
        "category_label": "ವರ್ಗವನ್ನು ಆಯ್ಕೆಮಾಡಿ", "choose_workspace": "ನೀವು ಹೇಗೆ ಪ್ರಾರಂಭಿಸಲು ಬಯಸುತ್ತೀರಿ?",
        "workspace_hint": "ಕಾರ್ಯಕ್ಷೇತ್ರವನ್ನು ಆಯ್ಕೆಮಾಡಿ. ನಂತರ ಬೇರೆ ಸಾಧನಕ್ಕೆ ಬದಲಾಯಿಸಬಹುದು.",
        "workspace_label": "ಕಾರ್ಯಕ್ಷೇತ್ರವನ್ನು ಆಯ್ಕೆಮಾಡಿ", "open_workspace": "ಕಾರ್ಯಕ್ಷೇತ್ರ ತೆರೆಯಿರಿ →",
        "signed_in": "ಸೈನ್ ಇನ್", "sign_out": "ಸೈನ್ ಔಟ್", "not_selected": "ಇನ್ನೂ ಆಯ್ಕೆ ಮಾಡಿಲ್ಲ",
    },
}


def sign_out() -> None:
    # Case details and document facts are session-only, so do not carry them to
    # the next person who signs in on this browser tab.
    st.session_state.clear()


def _set_stage(stage: str) -> None:
    st.session_state["setup_stage"] = stage
    st.session_state.pop("account_error", None)


def _submit_sign_in() -> None:
    username = st.session_state.get("signin_username", "")
    password = st.session_state.get("signin_password", "")
    try:
        user = authenticate(username, password)
        if user is None:
            st.session_state["account_error"] = "Incorrect username or password."
        else:
            st.session_state.clear()
            st.session_state["authenticated_user"] = user
            st.session_state["setup_stage"] = "language"
    except LoginLockedError as exc:
        st.session_state["account_error"] = str(exc)
    except (OSError, sqlite3.Error, AccountStorageError):
        st.session_state["account_error"] = "The account database could not be opened."
    finally:
        st.session_state["signin_password"] = ""


def _submit_registration() -> None:
    username = st.session_state.get("register_username", "")
    password = st.session_state.get("register_password", "")
    confirmation = st.session_state.get("register_confirmation", "")
    try:
        if password != confirmation:
            raise AccountError("The passwords do not match.")
        user = create_account(username, password)
        st.session_state.clear()
        st.session_state["authenticated_user"] = user
        st.session_state["setup_stage"] = "language"
    except AccountError as exc:
        st.session_state["account_error"] = str(exc)
    except (OSError, sqlite3.Error, AccountStorageError):
        st.session_state["account_error"] = "The account database could not be opened."
    finally:
        st.session_state["register_password"] = ""
        st.session_state["register_confirmation"] = ""


def _save_language() -> None:
    st.session_state["app_language"] = st.session_state["setup_language"]
    st.session_state["setup_stage"] = "category"


def _save_category() -> None:
    selected = st.session_state["setup_category"]
    st.session_state["issue_type"] = None if selected == NOT_SURE else selected
    st.session_state["setup_stage"] = "workspace"


def _open_workspace() -> None:
    st.session_state["navigation"] = st.session_state["setup_workspace"]
    st.session_state["setup_complete"] = True


def _show_progress(stage: str, language: str) -> None:
    text = FLOW_TEXT[language]
    stage_index = {"welcome": 0, "signin": 0, "register": 0, "language": 1, "category": 2, "workspace": 3}[stage]
    labels = [text["account"], text["language"], text["category"], text["workspace"]]
    with st.sidebar:
        st.markdown("## ⚖ NyayaSetu")
        st.caption(text["progress"])
        st.progress(stage_index / len(labels))
        for index, label in enumerate(labels):
            marker = "✓" if index < stage_index else "→" if index == stage_index else "○"
            st.write(f"{marker} {label}")
        user = st.session_state.get("authenticated_user")
        if user:
            st.divider()
            st.caption(f"{text['signed_in']}: {user}")
            if st.session_state.get("setup_language"):
                st.caption(f"{text['language']}: {st.session_state['setup_language']}")
            category = st.session_state.get("setup_category")
            if category:
                st.caption(f"{text['category']}: {gt(category)}")
            st.caption("Signing out clears unsaved work in this browser session.")
            st.button(text["sign_out"], key="setup_sign_out", on_click=sign_out)


def show_onboarding() -> bool:
    """Show setup until authenticated and complete; return True for the app."""
    user = st.session_state.get("authenticated_user")
    if user and st.session_state.get("setup_complete"):
        return True

    stage = st.session_state.get("setup_stage", "welcome")
    if not user and stage in {"language", "category", "workspace"}:
        stage = "welcome"
        st.session_state["setup_stage"] = stage
    language = st.session_state.get("app_language", "English")
    text = FLOW_TEXT[language]
    _show_progress(stage, language)

    if stage == "welcome":
        left, right = st.columns([1.3, 1], gap="large", vertical_alignment="center")
        with left:
            st.caption("NYAYASETU · LEGAL INTELLIGENCE")
            st.title("Your legal journey starts here.")
            st.write("Understand your situation, review your documents, and prepare your next steps in a language you choose.")
            with st.container(horizontal=True):
                st.button("Sign in", key="welcome_signin", type="primary", on_click=_set_stage, args=("signin",))
                st.button("Create an account", key="welcome_register", on_click=_set_stage, args=("register",))
            st.caption("Your account is stored with this app.")
        with right:
            with st.container(border=True):
                st.subheader("A clearer way forward")
                st.markdown("**01**  Sign in or create your account")
                st.markdown("**02**  Choose your language and issue")
                st.markdown("**03**  Pick the tool that fits your next step")
                st.caption("Your documents and drafts stay in the current browser session.")
                if os.getenv("NYAYASETU_HOSTED") == "1":
                    st.caption("Hosted sessions can disconnect. Save drafts regularly.")

    elif stage == "signin":
        st.title("Welcome back")
        st.markdown("Sign in to continue.")
        if error := st.session_state.pop("account_error", None):
            st.error(error)
        with st.form("signin_form", clear_on_submit=True, width=480):
            st.text_input("Username", key="signin_username", max_chars=64)
            st.text_input("Password", key="signin_password", type="password", max_chars=128)
            st.form_submit_button("Sign in", key="signin_submit", width="stretch", on_click=_submit_sign_in)
        st.caption("You will need to sign in again if you refresh or close this tab.")
        with st.container(horizontal=True):
            st.button("← Back", key="signin_back", on_click=_set_stage, args=("welcome",))
            st.button("Create an account", key="signin_register", on_click=_set_stage, args=("register",))

    elif stage == "register":
        st.title("Create your account")
        st.markdown("Create a username and password.")
        if error := st.session_state.pop("account_error", None):
            st.error(error)
        with st.form("register_form", clear_on_submit=True, width=480):
            st.text_input("Username", key="register_username", max_chars=64)
            st.text_input("Password", key="register_password", type="password", max_chars=128)
            st.text_input("Confirm password", key="register_confirmation", type="password", max_chars=128)
            st.caption("Use at least 10 characters. Password recovery is not available.")
            st.form_submit_button("Create account", key="register_submit", width="stretch", on_click=_submit_registration)
        st.button("← Back to sign in", key="register_back", on_click=_set_stage, args=("signin",))

    elif stage == "language":
        st.title("Choose your language")
        st.caption("अपनी भाषा चुनें · ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ")
        st.radio("Language / भाषा / ಭಾಷೆ", ["English", "Hindi", "Kannada"], index=None,
                 horizontal=True, key="setup_language", persist_state="session")
        st.button("Continue →", key="setup_language_next", type="primary",
                  disabled=not st.session_state.get("setup_language"), on_click=_save_language)

    elif stage == "category":
        st.title(text["choose_category"])
        st.write(text["category_hint"])
        category_choices = [*ISSUES, NOT_SURE]
        category_labels = {choice: gt(choice) for choice in category_choices}
        st.radio(text["category_label"], category_choices, format_func=category_labels.get, index=None,
                 key="setup_category", persist_state="session")
        back, forward = st.columns(2)
        back.button(text["back"], key="setup_category_back", on_click=_set_stage, args=("language",))
        forward.button(text["continue"], key="setup_category_next", type="primary",
                       disabled=not st.session_state.get("setup_category"), on_click=_save_category)

    elif stage == "workspace":
        st.title(text["choose_workspace"])
        st.write(text["workspace_hint"])
        labels = navigation_labels(language)
        st.radio(text["workspace_label"], NAVIGATION, format_func=labels.get, index=None,
                 key="setup_workspace", persist_state="session")
        back, forward = st.columns(2)
        back.button(text["back"], key="setup_workspace_back", on_click=_set_stage, args=("category",))
        forward.button(text["open_workspace"], key="setup_workspace_open", type="primary",
                       disabled=not st.session_state.get("setup_workspace"), on_click=_open_workspace)

    return False
