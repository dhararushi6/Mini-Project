# Person 2 — AI + RAG Deliverable

## Contribution

- Semantic retrieval with multilingual BGE-M3 embeddings.
- State and legal-domain filtering before the LLM sees passages.
- Optional multilingual cross-encoder reranking.
- Groq OpenAI-compatible generation, called only after retrieval.
- Citation gate that rejects missing or invalid [Source n] markers.
- English, Hindi and Kannada answer selection, source metadata, optional back-translation, and missing-evidence output.
- Search and answer API routes; local CLI indexing of the verified corpus.
- Official-source URL validation for .gov.in and .nic.in domains.

## Run locally

    pip install -r requirements.txt
    python scripts/build_consumer_corpus.py
    python scripts/index_consumer_corpus.py
    uvicorn backend.app.main:app --reload

Open http://127.0.0.1:8000/docs to try the API. Configure the Groq model and key in `.env`; see the root README. Citations are checked for valid markers but are not independently verified for claim support.

## Evaluation

Run `pytest` for automated behavior checks. Run `python scripts/evaluate_retrieval.py` after indexing both starter corpora to update the app's retrieval meter. Its small development questions do not measure legal-answer correctness or constitute independent validation.
