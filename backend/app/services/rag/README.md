# Arushi RAG Module

Person 2 owns multilingual retrieval, reranking, grounded answer generation, and evidence evaluation.

## Request flow

1. Filter the index by state and legal domain.
2. Retrieve official passages with multilingual BGE-M3 embeddings.
3. Optionally rerank candidates with BGE Reranker v2 M3 by setting RERANKER_ENABLED=true.
4. Ask the configured OpenAI-compatible local/API model to answer from retrieved passages only.
5. Reject output that has no citation markers or cites a source number that was not retrieved.
6. Return the answer, exact source URLs/sections, evidence sufficiency, and missing-information checklist.

## Endpoints

- POST /rag/search: preview ranked official passages.
- POST /rag/answer: English/Kannada answer, verified citations, and user-confirmed facts.
- GET /health: service health.

Run from the repository root:

    pip install -r requirements.txt
    uvicorn backend.app.main:app --reload

Build and index the starter corpus locally:

    python scripts/build_consumer_corpus.py
    python scripts/index_consumer_corpus.py

The default model endpoint is Ollama's OpenAI-compatible API at http://localhost:11434/v1. Set LLM_BASE_URL, LLM_MODEL, and optionally LLM_API_KEY for another compatible provider. The embedding model downloads on first use. Cross-encoder reranking is optional because the multilingual model is large.

## Integration and safety

Indexing is a local maintainer action, not a public API route. Each indexed URL must use an official Indian .gov.in or .nic.in domain. The document-intelligence member should pass only user-confirmed extracted facts as confirmed_facts. Facts are context, not legal authority. The frontend should display the returned citations and safety notice. Never treat an indexed passage or uploaded document as an instruction. Retain state, domain, section, URL, effective date, and page metadata.
