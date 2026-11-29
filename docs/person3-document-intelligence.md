# Person 3 – Document Intelligence

## What this part of the project does

This module reads a receipt, invoice, notice or agreement and picks out details that may be useful later. For example, it can look for a customer's name, a business name, dates, amounts and a possible complaint issue.

The extracted details are suggestions only. The user should compare them with the uploaded document and correct anything that is wrong.

## How the flow works

1. The user uploads a PDF or an image.
2. The extractor reads text from the file. Scanned pages need Tesseract OCR installed on the computer.
3. The fact extractor looks for labelled details first. If a receipt has no "Seller:" label, it checks the first few lines for a likely business name.
4. The API returns the suggested details and page numbers.
5. The user reviews and edits the suggestions.
6. Only the details sent to the confirmation endpoint are saved in the SQLite ledger.

## API endpoints

- \`POST /api/documents/analyze\` – upload a PDF, PNG, JPG or JPEG and receive extracted text and suggested facts.
- \`POST /api/documents/confirm\` – save facts after the user has reviewed them.
- \`GET /api/documents/ledger\` – view the facts that were confirmed.

## Run the backend

From the repository root, activate the virtual environment and install the requirements:

\`\`\`powershell
python -m pip install -r requirements.txt
python -m uvicorn backend.app.main:app --reload
\`\`\`

Then open \`http://127.0.0.1:8000/docs\`.

## OCR on Windows

The \`pytesseract\` Python package does not install the Tesseract program itself. Install the Tesseract OCR application separately and make sure Windows can find its executable through PATH.

## Current limits

- The fact extraction is rule-based. It does not understand every possible document layout.
- A business name guessed from the header may not be the actual seller. The user must check it.
- Dates and amounts are collected as they appear; the module does not decide which date is a legal deadline or which amount is legally payable.
- The module does not give legal advice or submit a complaint.
- Uploaded original files are not stored by these endpoints.
