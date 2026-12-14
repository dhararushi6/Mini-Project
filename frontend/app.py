
import os

import streamlit as st
from frontend.components.styles import load_styles
from frontend.components.navigation import NAVIGATION, navigation_labels as get_navigation_labels
from frontend.components.onboarding import FLOW_TEXT, show_onboarding, sign_out
from frontend.pages.assistant import show_assistant
from frontend.pages.documents import show_documents
from frontend.pages.complaint import show_complaint
from frontend.pages.deadlines import show_deadlines
from frontend.pages.accuracy import show_accuracy
from frontend.pages.guided import gt, show_guided
from frontend.translations import TRANSLATIONS
# ---------- PAGE CONFIGURATION ----------

st.set_page_config(
    page_title="NyayaSetu | Legal Intelligence",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_styles()

if not show_onboarding():
    st.stop()

INTERFACE_TEXT = {
    "English": {
        "choose_workspace": "Choose a workspace",
        "workspace": "Workspace",
        "change_workspace": "You can also choose a workspace on the main page.",
        "your_selections": "Your selections",
        "language": "Language",
        "issue_type": "Issue type",
        "not_selected": "Not selected yet",
        "guided_progress": "Guided help progress",
        "step": "Step {current} of {total}",
    },
    "Hindi": {
        "choose_workspace": "कार्यक्षेत्र चुनें",
        "workspace": "कार्यक्षेत्र",
        "change_workspace": "आप मुख्य पृष्ठ पर भी कार्यक्षेत्र चुन सकते हैं।",
        "your_selections": "आपके चयन",
        "language": "भाषा",
        "issue_type": "समस्या का प्रकार",
        "not_selected": "अभी चयन नहीं किया",
        "guided_progress": "मार्गदर्शित सहायता की प्रगति",
        "step": "चरण {current} / {total}",
    },
    "Kannada": {
        "choose_workspace": "ಕಾರ್ಯಕ್ಷೇತ್ರವನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "workspace": "ಕಾರ್ಯಕ್ಷೇತ್ರ",
        "change_workspace": "ಮುಖ್ಯ ಪುಟದಲ್ಲಿಯೂ ಕಾರ್ಯಕ್ಷೇತ್ರವನ್ನು ಆಯ್ಕೆಮಾಡಬಹುದು.",
        "your_selections": "ನಿಮ್ಮ ಆಯ್ಕೆಗಳು",
        "language": "ಭಾಷೆ",
        "issue_type": "ಸಮಸ್ಯೆಯ ಪ್ರಕಾರ",
        "not_selected": "ಇನ್ನೂ ಆಯ್ಕೆ ಮಾಡಿಲ್ಲ",
        "guided_progress": "ಮಾರ್ಗದರ್ಶಿತ ಸಹಾಯದ ಪ್ರಗತಿ",
        "step": "ಹಂತ {current} / {total}",
    },
}
GUIDED_STEPS = [
    "1. Tell us what happened",
    "2. Review your problem",
    "3. Add documents, if you have them",
    "4. Explore what to do next",
    "5. Review your complaint draft",
]


def navigate_to(destination):
    st.session_state["navigation"] = destination


def navigate_from_sidebar():
    st.session_state["navigation"] = st.session_state["sidebar_navigation"]

# ---------- MAIN SELECTIONS ----------

with st.container(border=True):
    language = st.selectbox(
        "Select language / भाषा / ಭಾಷೆ",
        ["English", "Hindi", "Kannada"],
        key="app_language",
        width=280,
    )
    t = TRANSLATIONS[language]
    ui = INTERFACE_TEXT[language]
    navigation_labels = get_navigation_labels(language)
    page = st.radio(
        ui["choose_workspace"],
        NAVIGATION,
        format_func=navigation_labels.get,
        horizontal=True,
        width="stretch",
        key="navigation",
    )
    if page not in ("Guided help", "Complaint Studio"):
        st.selectbox(
            "Issue type (confirm your choice)",
            ["Consumer", "Homebuyer / builder", "Tenant / rental"],
            format_func=gt,
            index=None,
            placeholder="Choose a category",
            key="issue_type",
            persist_state="session",
            width=360,
        )
        st.caption("Current source coverage is limited to Karnataka. Confirm applicability with an official service.")


# ---------- SIDEBAR NAVIGATION AND SUMMARY ----------

with st.sidebar:
    st.markdown(
        """
        <div style="padding: 0.5rem 0 2rem 0;">
            <div style="font-size: 2rem; color: #C6A66B;">⚖</div>
            <div style="font-family: 'Playfair Display', serif;
                        font-size: 1.8rem; font-weight: 700;">
                Nyaya<span style="color:#C6A66B;">Setu</span>
            </div>
            <div style="color:#A1A1AA; font-size:0.9rem; margin-top:4px;">
                न्यायसेतु
            </div>
            <div style="color:#A1A1AA; font-size:0.72rem;
                        letter-spacing:2px; margin-top:5px;">
                LEGAL INTELLIGENCE PLATFORM
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state.get("sidebar_navigation") != page:
        st.session_state["sidebar_navigation"] = page
    st.radio(
        ui["workspace"],
        NAVIGATION,
        format_func=navigation_labels.get,
        key="sidebar_navigation",
        on_change=navigate_from_sidebar,
    )
    st.caption(ui["change_workspace"])

    st.divider()
    st.markdown(f"**{ui['your_selections']}**")
    st.caption(f"{FLOW_TEXT[language]['signed_in']}: {st.session_state['authenticated_user']}")
    st.caption(f"{ui['language']}: {language}")
    selected_issue = st.session_state.get("issue_type")
    if page == "Guided help" and st.session_state.get("guided_step", 0) > 0:
        selected_issue = st.session_state.get("guided_case", {}).get("issue", selected_issue)
    st.caption(f"{ui['issue_type']}: {gt(selected_issue) if selected_issue else ui['not_selected']}")

    if page == "Guided help" or "guided_step" in st.session_state:
        step = st.session_state.get("guided_step", 0)
        st.divider()
        st.markdown(f"**{ui['guided_progress']}**")
        st.progress((step + 1) / len(GUIDED_STEPS), text=ui["step"].format(current=step + 1, total=len(GUIDED_STEPS)))
        st.caption(gt(GUIDED_STEPS[step]))

    st.divider()
    st.caption("Signing out clears unsaved work in this browser session.")
    if os.getenv("NYAYASETU_HOSTED") == "1":
        st.caption("Hosted sessions can disconnect. Save drafts regularly.")
    st.button(FLOW_TEXT[language]["sign_out"], key="workspace_sign_out", on_click=sign_out)
    st.markdown(
        """
        <div style="color:#A1A1AA; font-size:0.8rem; line-height:1.8;">
            <span style="color:#C6A66B;">●</span> Prototype environment
            <br>
            Evidence-aware legal assistance
        </div>
        """,
        unsafe_allow_html=True
    )


# ---------- MAIN CONTENT ----------


if page == "Guided help":
    show_guided()

elif page == "Overview":

    st.markdown(
        f'<div class="eyebrow">{t["eyebrow"]}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="hero-title">
            {t["hero_line1"]}<br>
            <span>{t["hero_line2"]}</span>
        </div>
        <div class="muted-text">
            {t["hero_description"]}
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")
    st.write("")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f"""
            <div class="feature-card">
                <div class="feature-icon">⌕</div>
                <div class="feature-title">{t["assistant"]}</div>
                <div class="feature-description">
                    {t["feature1_description"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.button(t["assistant"] + " →", key="overview_assistant", width="stretch",
                  on_click=navigate_to, args=("Legal Assistant",))

    with col2:
        st.markdown(
            f"""
            <div class="feature-card">
                <div class="feature-icon">▤</div>
                <div class="feature-title">{t["documents"]}</div>
                <div class="feature-description">
                    {t["feature2_description"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.button(t["documents"] + " →", key="overview_documents", width="stretch",
                  on_click=navigate_to, args=("Document Intelligence",))

    with col3:
        st.markdown(
            f"""
            <div class="feature-card">
                <div class="feature-icon">✧</div>
                <div class="feature-title">{t["complaint"]}</div>
                <div class="feature-description">
                    {t["feature3_description"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.button(t["complaint"] + " →", key="overview_complaint", width="stretch",
                  on_click=navigate_to, args=("Complaint Studio",))

    st.write("")
    st.write("")

    st.markdown(
        f'<div class="eyebrow">{t["get_started"]}</div>',
        unsafe_allow_html=True
    )

    st.markdown(f"### {t['today']}")

    shortcuts = [
        ("Guided help", {"English": "Guided help", "Hindi": "मार्गदर्शित सहायता", "Kannada": "ಮಾರ್ಗದರ್ಶಿತ ಸಹಾಯ"}[language]),
        ("Deadline Guard", {"English": "Deadline Guard", "Hindi": "समय सीमा जांच", "Kannada": "ಗಡುವು ಪರಿಶೀಲನೆ"}[language]),
        ("Accuracy Meter", {"English": "Testing results", "Hindi": "परीक्षण परिणाम", "Kannada": "ಪರೀಕ್ಷಾ ಫಲಿತಾಂಶಗಳು"}[language]),
    ]
    shortcut_columns = st.columns(3)
    for column, (destination, label) in zip(shortcut_columns, shortcuts):
        with column:
            st.button(label + " →", key=f"overview_{destination}", width="stretch",
                      on_click=navigate_to, args=(destination,))

    action1, action2 = st.columns(2)

    with action1:
        st.button(
            t["ask_button"],
            width="stretch",
            on_click=navigate_to,
            args=("Legal Assistant",)
        )

    with action2:
        st.button(
            t["analyse_button"],
            width="stretch",
            on_click=navigate_to,
            args=("Document Intelligence",)
        )

elif page == "Legal Assistant":
    if st.session_state.get("issue_type"):
        show_assistant()
    else:
        st.info("Choose an issue type above to continue.")

elif page == "Document Intelligence":
    show_documents()

elif page == "Complaint Studio":
    st.subheader("Prepare your complaint")
    st.write("For a guided complaint, start with your problem, review the details, add documents, and explore the sources before drafting.")
    st.button("Start or continue guided help", key="complaint_start_guided",
              on_click=navigate_to, args=("Guided help",), type="primary")
    st.caption("You can also use the manual drafting workspace below.")
    st.selectbox("Issue type (confirm your choice)",
                 ["Consumer", "Homebuyer / builder", "Tenant / rental"],
                 index=None, placeholder="Choose a category", key="issue_type", persist_state="session")
    if st.session_state.get("issue_type"):
        show_complaint()
    else:
        st.info("Choose an issue type above to continue.")

elif page == "Deadline Guard":
    if st.session_state.get("issue_type"):
        show_deadlines()
    else:
        st.info("Choose an issue type above to continue.")

elif page == "Accuracy Meter":
    show_accuracy()

