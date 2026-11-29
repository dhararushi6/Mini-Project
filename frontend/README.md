# Streamlit RAG Demo

A working user interface for the Person 2 evidence-first legal RAG API.

## Run locally

Start the FastAPI backend first from the repository root:

```powershell
.\\.venv\\Scripts\\python.exe -m uvicorn backend.app.main:app --reload
```

In a second terminal, start Streamlit:

```powershell
.\\.venv\\Scripts\\streamlit.exe run frontend/streamlit_app.py
```

Open the URL shown by Streamlit (normally `http://localhost:8501`).

## What it includes

- English, Kannada, and Hindi answer selection
- Confirmed-facts input
- Official source links and citation labels
- Missing-evidence and legal-safety notices
- Connection to `POST /rag/answer`

The screen is a focused RAG demo. Person 4 can integrate it later with document upload, OCR, voice input, fact confirmation, and the complaint-draft workflow.
