# Regional Language Legal RAG

An evidence-aware legal-information assistant for regional-language users. The first version focuses on one state and legal domain, retrieves official passages, extracts user-confirmed facts from uploaded documents, and provides cited explanations and reviewable drafts.

## Project structure

- `backend/` - FastAPI services and the RAG pipeline
- `frontend/` - Streamlit user interface
- `data/` - local development data folders; source material is not committed
- `docs/` - architecture and project documentation
- `scripts/` - ingestion and maintenance utilities
- `tests/` - automated tests

## Run locally

Create and activate a virtual environment, then install the project dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Start the FastAPI backend in the first terminal:

```powershell
python -m uvicorn backend.app.main:app --reload
```

Start the Streamlit interface in a second terminal:

```powershell
python -m streamlit run frontend/app.py
```

The API documentation is available at `http://127.0.0.1:8000/docs`; the Streamlit
screen normally opens at `http://localhost:8501`.

## Person 3 – Document Intelligence

The document review screen is in `frontend/app.py`. It uploads a PDF or image to
FastAPI, displays candidate facts in an editable table, and sends the user's
confirmed values to the SQLite Fact Ledger. Extracted values are suggestions and
must be checked against the original document.
