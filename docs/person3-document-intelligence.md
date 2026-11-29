# Person 3 – Document Intelligence

## Scope

This module accepts PDF, PNG, JPG, and JPEG documents; extracts text; identifies candidate facts; and stores facts only after the user confirms them.

## API

- `POST /api/documents/analyze` – multipart upload; returns extracted text, page text, candidate facts, source page numbers, warnings, and a document ID.
- `POST /api/documents/confirm` – accepts user-reviewed facts and stores them in SQLite.
- `GET /api/documents/ledger` – lists confirmed documents and facts.

## Run

Install dependencies from the repository root:

```bash
pip install -r requirements.txt
```

Start the API:

```bash
uvicorn backend.app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` and try the Document Intelligence endpoints.

## OCR setup

The Python package `pytesseract` is only a wrapper. Install the Tesseract OCR application separately and ensure its executable is on PATH. On Windows, if needed, set `pytesseract.pytesseract.tesseract_cmd` to the installed executable path.

## Fact confirmation and safety

- Extracted facts are candidates, not verified facts.
- The client must show the candidate facts and let the user edit them before calling `/confirm`.
- Only confirmed facts are stored in the local SQLite ledger.
- Original uploaded file bytes and full extracted text are not persisted by these endpoints.
- Do not use extracted facts as legal authority. Legal passages must come from the separate official-source RAG corpus.
- This starter does not calculate legal deadlines or submit complaints.
