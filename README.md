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
3. Copy `.env.example` to `.env`.
4. Create a Groq API key at [Groq Console](https://console.groq.com/keys), then set `GROQ_API_KEY` in your local `.env`. Never commit the real key.
5. Build the first-run verified demo corpus with `python scripts/build_consumer_corpus.py`.
6. Index it with `python scripts/index_consumer_corpus.py`.
7. Run `uvicorn backend.app.main:app --reload`.

The answer endpoint uses Groq's online, OpenAI-compatible API with `openai/gpt-oss-20b` by default. Retrieval runs first against the local official-source index; the LLM receives only the retrieved passages and confirmed user facts. English (`en`), Kannada (`kn`), and Hindi (`hi`) are supported.

The first-run corpus contains short, citable passages from official Indian consumer-law sources so the application remains testable when government PDF servers are unavailable. To create the full 200-300 passage corpus once those servers are reachable, run `python scripts/build_consumer_corpus.py --refresh-official`.
