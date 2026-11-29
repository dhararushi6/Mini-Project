# Document Intelligence screen

This Streamlit page lets a user upload a document, review the extracted details,
edit incorrect values, and save only the details they confirm.

## Run it locally

Open two PowerShell terminals from the repository folder.

**Terminal 1 – start the FastAPI backend**

```powershell
..venvScriptsActivate.ps1
python -m uvicorn backend.app.main:app --reload
```

**Terminal 2 – start the Streamlit screen**

```powershell
..venvScriptsActivate.ps1
python -m streamlit run frontend/app.py
```

Streamlit normally opens at http://localhost:8501.

The page sends requests to `http://127.0.0.1:8000`. To use another backend
address, set `API_BASE_URL` before starting Streamlit.

## User flow

1. Upload a PDF or image.
2. Select **Analyze document**.
3. Check the suggested fields and edit the values that need correction.
4. Select **Confirm these details** to save them in the backend Fact Ledger.
5. Use **View confirmed Fact Ledger** in the sidebar to see saved records.

The original uploaded file is processed by the backend but is not stored by this
screen. OCR for scanned documents requires the separate Tesseract application.
