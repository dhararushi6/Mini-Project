---
title: NyayaSetu Legal RAG
emoji: ⚖️
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
---

# Regional Language Legal RAG

An evidence-aware legal-information assistant for regional-language users. The first version focuses on one state and legal domain, retrieves official passages, extracts user-confirmed facts from uploaded documents, and provides cited explanations and reviewable drafts.

## Project structure

- `backend/` - FastAPI services and the RAG pipeline
- `frontend/` - user interface application
- `data/` - local development data folders; source material is not committed
- `docs/` - architecture and project documentation
- `scripts/` - ingestion and maintenance utilities
- `tests/` - automated tests

## Start here

For the containerized Vercel setup with persistent accounts, see
[Vercel deployment](docs/vercel-deployment.md).

1. Create a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env`.
4. Create a Groq API key at [Groq Console](https://console.groq.com/keys), then set `GROQ_API_KEY` in your local `.env`. Never commit the real key.
5. Build the first-run demo corpus with `python scripts/build_consumer_corpus.py`.
6. Index it with `python scripts/index_consumer_corpus.py`.
7. Run `uvicorn backend.app.main:app --reload`.

8. In a second terminal, run `streamlit run frontend/app.py` and open `http://localhost:8501`.
   Create a local account or sign in, then choose your language, issue category, and workspace. Accounts are stored locally with bcrypt password hashes in `data/processed/accounts.sqlite3`; this prototype has no password recovery. Signing out clears session-only drafts and document facts. The separate FastAPI service is not protected by these Streamlit accounts, so this setup is intended for local use.
9. For the small housing and tenancy starter sources, run `python scripts/index_consumer_corpus.py --input data/seed/official_housing_tenancy_demo.jsonl`.
10. Run `python scripts/index_consumer_corpus.py --input data/seed/statutory_excerpts.jsonl`. Set HF_HUB_OFFLINE=1 before startup when BGE-M3 is fully cached.
11. To update the accuracy meter, run `python scripts/evaluate_retrieval.py` after indexing. The report is stored locally under `data/processed/`.

The answer endpoint uses Groq's online, OpenAI-compatible API with `openai/gpt-oss-20b` by default. The user's question and retrieved source text are sent to the configured provider. Confirmed document facts are included only when selected in the interface. The optional back-translation makes an additional provider request. Speech transcription sends a recording to Google's speech recognition service, and browser speech output depends on the device's voice service. English (`en`), Kannada (`kn`), and Hindi (`hi`) are supported in the prototype.

The Streamlit document screen uses the shared extraction code and keeps selected facts in the current browser session. It accepts PDF, PNG, JPG, DOCX and TXT. Scanned PDFs and image files additionally require a separately installed Tesseract OCR executable and suitable language packs; installing the Python package alone is not enough. Put the executable on `PATH`, use the default Windows installation location, or set `TESSERACT_CMD` to its full path. Run `python scripts/setup_ocr_languages.py` to download the English, Hindi and Kannada fast language data to the ignored local project cache. Extracted facts must be reviewed. The optional persistent API ledger requires a separate bearer token per user. Configure LEDGER_TOKEN_HASHES with comma-separated SHA-256 hex digests of high-entropy random tokens in the backend environment. Keep the raw tokens private. Unconfigured access is denied. Legacy shared data stays separate. Rotating a token creates a new ledger.

The deadline screen currently describes section 69 for consumer commission complaints and shows an illustrative two-year anniversary of a user-selected candidate date. It does not determine the last day to file. Homebuyer defect notices and Karnataka rent arrears demands have separate reference dates. These checks do not cover delayed possession or deposit refunds. Back-translation and uncalibrated semantic similarity assist human review; they cannot certify meaning. The complaint screen creates a general editable draft, not a verified official form, and never files it.

The accuracy meter shows Recall@3 and top-1 hits on a small set of development questions constructed around the starter corpus. It is a retrieval check, not accuracy of answers, citations, law, languages, OCR, or the system as a whole. The index combines summaries with short excerpts; consult the linked official sources. Small source coverage, currentness, applicability, privacy controls and model output must be independently reviewed before real use.

The first-run corpus contains short source-linked consumer-law summaries so the application remains testable when government PDF servers are unavailable. To create a larger corpus from the official PDFs once reachable, run `python scripts/build_consumer_corpus.py --refresh-official` and then re-index. Review the resulting corpus and source dates before relying on it.
