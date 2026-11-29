# Person 2 — AI + RAG Deliverable

## Contribution

- Semantic retrieval with multilingual BGE-M3 embeddings.
- State and legal-domain filtering before the LLM sees passages.
- Optional multilingual cross-encoder reranking.
- OpenAI-compatible model connection (Ollama by default), called only after retrieval.
- Citation gate that rejects missing or invalid [Source n] markers.
- English and Kannada answer selection, source metadata, and missing-evidence output.
- Search and answer API routes; local CLI indexing of the verified corpus.
- Official-source URL validation for .gov.in and .nic.in domains.

## Run locally

    pip install -r requirements.txt
    python scripts/build_consumer_corpus.py
    python scripts/index_consumer_corpus.py
    uvicorn backend.app.main:app --reload

Open http://127.0.0.1:8000/docs to try the API. Configure an OpenAI-compatible model endpoint in .env; Ollama may use http://localhost:11434/v1.

## Evaluation

Run pytest tests/test_rag_evaluation.py. The starter bilingual query set is data/evaluation/karnataka_consumer_queries.jsonl. The tests cover Recall@k, citation coverage, abstention when retrieval is empty, invalid citation rejection, Kannada cited output, and official-source URL validation. Review retrieval against the bilingual set after indexing the actual source corpus; the tests check behavior, not legal correctness.
