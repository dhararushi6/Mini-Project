# Person 2 — AI + RAG Deliverable

## Contribution

- Semantic retrieval with multilingual BGE-M3 embeddings.
- State and legal-domain filtering before the LLM sees passages.
- Optional multilingual cross-encoder reranking.
- OpenAI-compatible model connection (Ollama by default), called only after retrieval.
- Citation gate that rejects missing or invalid [Source n] markers.
- English and Kannada answer selection, source metadata, and missing-evidence output.
- API routes for retrieval preview, answer generation, and corpus indexing.

## Run locally

    pip install -r requirements.txt
    uvicorn backend.app.main:app --reload

Open http://127.0.0.1:8000/docs to try the API. Populate the Chroma index with verified official LegalChunk records before asking legal questions. Configure an OpenAI-compatible model endpoint in .env; Ollama may use http://localhost:11434/v1.

## Evaluation

Run pytest tests/test_rag_evaluation.py. The tests cover Recall@k, citation coverage, abstention when retrieval is empty, invalid citation rejection, and a Kannada response with a citation. These checks validate behavior, not legal correctness; source accuracy and retrieval quality still need review against a labeled set of real English and Kannada queries.
