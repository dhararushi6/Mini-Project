"""Streamlit screen for reviewing and confirming extracted document facts.

Start the FastAPI backend first, then run this file with Streamlit.
The uploaded file is sent to FastAPI; this screen does not save the original file.
"""

import os
from typing import Any

import pandas as pd
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
ANALYZE_URL = f"{API_BASE_URL}/api/documents/analyze"
CONFIRM_URL = f"{API_BASE_URL}/api/documents/confirm"
LEDGER_URL = f"{API_BASE_URL}/api/documents/ledger"

st.set_page_config(
    page_title="Document Fact Review",
    page_icon="📄",
    layout="wide",
)

st.title("Document Intelligence")
st.caption(
    "Upload a document, check the details found by the system, "
    "and correct them before saving."
)

st.info(
    "The extracted details are suggestions, not verified facts or legal advice. "
    "Please compare each value with the original document."
)

def load_fact_ledger() -> None:
    """Load confirmed documents and keep the result visible after reruns."""
    try:
        response = requests.get(LEDGER_URL, timeout=15)
        response.raise_for_status()
        payload = response.json()
        documents = payload.get("documents", []) if isinstance(payload, dict) else []
        st.session_state["ledger_documents"] = documents
        st.session_state["show_ledger"] = True
        st.session_state.pop("ledger_error", None)
    except (requests.RequestException, ValueError, TypeError) as exc:
        st.session_state["ledger_error"] = str(exc)
        st.session_state["show_ledger"] = False


with st.sidebar:
    st.subheader("Backend connection")
    st.write(API_BASE_URL)
    st.caption("Start FastAPI in a separate terminal before using this page.")

    st.button(
        "View confirmed Fact Ledger",
        use_container_width=True,
        on_click=load_fact_ledger,
    )

    if st.button("Hide Fact Ledger", use_container_width=True):
        st.session_state["show_ledger"] = False

if st.session_state.get("ledger_error"):
    st.error(f"Could not load the Fact Ledger: {st.session_state['ledger_error']}")

if st.session_state.get("show_ledger"):
    documents = st.session_state.get("ledger_documents", [])
    st.divider()
    st.subheader("Previously confirmed documents")
    st.success(f"Fact Ledger loaded: {len(documents)} confirmed document(s).")
    if not documents:
        st.info("No documents have been confirmed yet.")
    else:
        for document in documents:
            filename = document.get("filename", "Untitled document")
            confirmed_at = document.get("confirmed_at", "")
            date_label = confirmed_at[:10] if confirmed_at else "Date unavailable"
            with st.expander(f"{filename} · {date_label}", expanded=True):
                facts = document.get("facts", [])
                if facts:
                    st.dataframe(
                        pd.DataFrame(facts),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info("This confirmed document has no saved fact rows.")

st.subheader("1. Upload a document")
uploaded_file = st.file_uploader(
    "Choose a PDF, PNG or JPG file",
    type=["pdf", "png", "jpg", "jpeg"],
    help="For scanned pages, the backend also needs the Tesseract OCR application.",
)

if uploaded_file is not None:
    if st.button("Analyze document", type="primary"):
        with st.spinner("Reading the document and finding possible details..."):
            try:
                response = requests.post(
                    ANALYZE_URL,
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type or "application/octet-stream",
                        )
                    },
                    timeout=120,
                )
                response.raise_for_status()
                st.session_state["document_analysis"] = response.json()
                st.session_state.pop("document_confirmed", None)
            except requests.RequestException as exc:
                detail = ""
                if getattr(exc, "response", None) is not None:
                    try:
                        detail = exc.response.json().get("detail", "")
                    except ValueError:
                        detail = exc.response.text
                st.error(detail or f"Could not analyze the document: {exc}")

analysis: dict[str, Any] | None = st.session_state.get("document_analysis")

if analysis:
    st.divider()
    st.subheader("2. Check the extracted information")
    st.write(f"**File:** {analysis['filename']}")
    st.write(f"**Pages found:** {analysis['page_count']}")

    for warning in analysis.get("warnings", []):
        st.warning(warning)

    facts = analysis.get("extracted_facts", [])
    if not facts:
        st.warning("No possible facts were found. You can still review the extracted text.")
    else:
        st.write(
            "Change a value if it is incorrect. Fields and page numbers are shown "
            "for reference; the values are the parts you can edit."
        )

        starting_rows = [
            {
                "field": item.get("field", ""),
                "value": item.get("value", ""),
                "source_page": item.get("source_page"),
            }
            for item in facts
        ]

        with st.form("review_facts_form"):
            edited_rows = st.data_editor(
                pd.DataFrame(starting_rows),
                use_container_width=True,
                hide_index=True,
                num_rows="fixed",
                disabled=["field", "source_page"],
                column_config={
                    "field": st.column_config.TextColumn("Information"),
                    "value": st.column_config.TextColumn(
                        "Extracted value (you can edit this)",
                        width="large",
                    ),
                    "source_page": st.column_config.NumberColumn(
                        "Page",
                        help="Page where the value was found, when available.",
                        format="%d",
                    ),
                },
                key=f"fact_editor_{analysis['document_id']}",
            )
            confirmed = st.form_submit_button(
                "Confirm these details",
                type="primary",
                use_container_width=True,
            )

        if confirmed:
            clean_facts = []
            for row in edited_rows.to_dict(orient="records"):
                page = row.get("source_page")
                clean_facts.append(
                    {
                        "field": str(row.get("field", "")).strip(),
                        "value": str(row.get("value", "") or "").strip(),
                        "source_page": int(page) if pd.notna(page) else None,
                    }
                )

            try:
                save_response = requests.post(
                    CONFIRM_URL,
                    json={
                        "document_id": analysis["document_id"],
                        "filename": analysis["filename"],
                        "facts": clean_facts,
                    },
                    timeout=30,
                )
                save_response.raise_for_status()
                st.session_state["document_confirmed"] = save_response.json()
                st.success("Your reviewed details have been saved in the Fact Ledger.")
            except requests.RequestException as exc:
                detail = ""
                if getattr(exc, "response", None) is not None:
                    try:
                        detail = exc.response.json().get("detail", "")
                    except ValueError:
                        detail = exc.response.text
                st.error(detail or f"Could not save the confirmed details: {exc}")

    with st.expander("See the text read from the document"):
        for page in analysis.get("pages", []):
            st.markdown(f"**Page {page['page_number']}**")
            st.text(page.get("text") or "No readable text on this page.")

saved = st.session_state.get("document_confirmed")
if saved:
    st.divider()
    st.subheader("3. Confirmation receipt")
    st.success(f"Saved: {saved['filename']}")
    st.caption(f"Confirmed at: {saved['confirmed_at']}")
    st.dataframe(
        pd.DataFrame(saved.get("facts", [])),
        use_container_width=True,
        hide_index=True,
    )
    st.caption(saved.get("notice", ""))
