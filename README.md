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

1. Create a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set local values.
4. Build the first-run verified demo corpus with `python scripts/build_consumer_corpus.py`.
5. Index it with `python scripts/index_consumer_corpus.py`.
6. Run `uvicorn backend.app.main:app --reload`.

The first-run corpus contains short, citable passages from official Indian consumer-law sources so the application remains testable when government PDF servers are unavailable. To create the full 200-300 passage corpus once those servers are reachable, run `python scripts/build_consumer_corpus.py --refresh-official`.
