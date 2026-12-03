
import streamlit as st
from frontend.components.styles import load_styles
from frontend.pages.assistant import show_assistant
from frontend.pages.documents import show_documents
from frontend.pages.complaint import show_complaint
from frontend.translations import TRANSLATIONS
# ---------- PAGE CONFIGURATION ----------

st.set_page_config(
    page_title="NyayaSetu | Legal Intelligence",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_styles()
def navigate_to(destination):
    st.session_state["navigation"] = destination

# ---------- SIDEBAR ----------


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
        unsafe_allow_html=True
    )
    language = st.selectbox(
    "Select language / भाषा / ಭಾಷೆ",
    ["English", "Hindi", "Kannada"],
    key="app_language"
)

    t = TRANSLATIONS[language]

    st.markdown("---")
    st.markdown("**WORKSPACE**")

    page = st.radio(
    "Navigation",
    [
        "Overview",
        "Legal Assistant",
        "Document Intelligence",
        "Complaint Studio"
    ],
    format_func=lambda option: {
        "Overview": t["overview"],
        "Legal Assistant": t["assistant"],
        "Document Intelligence": t["documents"],
        "Complaint Studio": t["complaint"]
    }[option],
    label_visibility="collapsed",
    key="navigation"
)

    st.markdown("---")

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


if page == "Overview":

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

    st.write("")
    st.write("")

    st.markdown(
        f'<div class="eyebrow">{t["get_started"]}</div>',
        unsafe_allow_html=True
    )

    st.markdown(f"### {t['today']}")

    action1, action2 = st.columns(2)

    with action1:
        st.button(
            t["ask_button"],
            use_container_width=True,
            on_click=navigate_to,
            args=("Legal Assistant",)
        )

    with action2:
        st.button(
            t["analyse_button"],
            use_container_width=True,
            on_click=navigate_to,
            args=("Document Intelligence",)
        )

elif page == "Legal Assistant":
    show_assistant()

elif page == "Document Intelligence":
    show_documents()

elif page == "Complaint Studio":
    show_complaint()

