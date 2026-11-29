from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import streamlit as st

DEFAULT_API_URL = "http://127.0.0.1:8000"

LANGUAGES = {
    "English": "en",
    "ಕನ್ನಡ (Kannada)": "kn",
    "हिन्दी (Hindi)": "hi",
}


def ask_api(api_url: str, payload: dict) -> dict:
    request = Request(
        f"{api_url.rstrip('/')}/rag/answer",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=120) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"API error {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(
            "Cannot reach the API. Start FastAPI first with: "
            "python -m uvicorn backend.app.main:app --reload"
        ) from exc


def show_sources(citations: list[dict]) -> None:
    st.subheader("Official sources")
    if not citations:
        st.info("No official sources were returned for this question.")
        return

    for index, citation in enumerate(citations, start=1):
        label = citation.get("label", f"Source {index}")
        url = citation.get("url", "")
        chunk_id = citation.get("chunk_id", "")
        with st.expander(f"[Source {index}] {label}", expanded=index == 1):
            if url:
                st.link_button("Open official source", url, type="secondary")
            if chunk_id:
                st.caption(f"Reference ID: {chunk_id}")


st.set_page_config(
    page_title="NyaayaSetu | Legal RAG",
    page_icon="⚖️",
    layout="wide",
)

st.markdown(
    """
    <style>
      .stApp { background: #f6f8fc; }
      .hero {
        background: linear-gradient(120deg, #162447, #1f4068);
        color: white;
        padding: 2rem;
        border-radius: 18px;
        margin-bottom: 1.5rem;
      }
      .hero h1 { margin: 0; font-size: 2.3rem; }
      .hero p { margin: .5rem 0 0; opacity: .9; }
      .small-note { color: #52606d; font-size: .9rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>⚖️ NyaayaSetu</h1>
      <p>Evidence-first legal information for Karnataka consumer questions.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Settings")
    api_url = st.text_input("Backend API URL", value=DEFAULT_API_URL)
    state = st.selectbox("State", ["Karnataka"], index=0)
    domain = st.selectbox("Legal domain", ["consumer"], index=0)
    st.divider()
    st.caption("Answers are generated only after retrieving official legal passages.")

left, right = st.columns([2, 1])

with left:
    st.subheader("Ask a legal-information question")
    question = st.text_area(
        "Your question",
        placeholder="Example: Can I file a consumer complaint online?",
        height=130,
    )
    language_name = st.selectbox("Answer language", list(LANGUAGES))
    facts_text = st.text_area(
        "Confirmed facts (optional)",
        placeholder="One verified fact per line, e.g.\nPurchase date: 12 January 2026\nAmount paid: ₹2,500",
        height=110,
    )
    ask = st.button("Ask Legal Assistant", type="primary", use_container_width=True)

with right:
    st.subheader("How it stays safe")
    st.markdown(
        """
        1. Retrieves official passages first  
        2. Generates only from those passages  
        3. Shows exact source links  
        4. Warns when evidence is missing  
        """
    )
    st.warning("This tool provides legal information, not legal advice.")

if ask:
    if len(question.strip()) < 3:
        st.error("Please enter a question with at least 3 characters.")
    else:
        facts = [line.strip() for line in facts_text.splitlines() if line.strip()]
        payload = {
            "question": question.strip(),
            "state": state,
            "domain": domain,
            "language": LANGUAGES[language_name],
            "confirmed_facts": facts,
        }

        with st.spinner("Searching official legal sources and preparing a cited response..."):
            try:
                result = ask_api(api_url, payload)
            except RuntimeError as exc:
                st.error(str(exc))
            else:
                st.divider()
                st.subheader("Cited answer")
                if result.get("sufficient_evidence"):
                    st.success("Relevant official passages were found.")
                else:
                    st.warning("The evidence may be incomplete. Review the official sources below.")

                st.markdown(result.get("answer", "No answer was returned."))
                safety_notice = result.get("safety_notice")
                if safety_notice:
                    st.info(safety_notice)

                missing = result.get("missing_information") or []
                if missing:
                    st.subheader("What is still needed")
                    for item in missing:
                        st.write(f"• {item}")

                show_sources(result.get("citations") or [])

st.divider()
st.markdown(
    '<p class="small-note">NyaayaSetu does not submit complaints or replace a qualified legal professional. '
    'Always verify the cited source before acting.</p>',
    unsafe_allow_html=True,
)
