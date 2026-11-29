from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Literal
from urllib.error import URLError
from urllib.request import Request, urlopen

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.rag.models import LegalChunk
from backend.app.services.rag.retriever import CitationAwareRetriever, make_cross_encoder_reranker
from backend.app.services.rag.service import LegalRAGService

router = APIRouter(prefix="/rag", tags=["legal RAG"])


class AnswerRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    state: str = Field(default_factory=lambda: os.getenv("STATE", "Karnataka"), min_length=2)
    domain: str = Field(default_factory=lambda: os.getenv("LEGAL_DOMAIN", "consumer"), min_length=2)
    language: Literal["en", "kn"] = "en"
    confirmed_facts: list[str] = Field(default_factory=list, max_length=30)


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)
    state: str = Field(default_factory=lambda: os.getenv("STATE", "Karnataka"), min_length=2)
    domain: str = Field(default_factory=lambda: os.getenv("LEGAL_DOMAIN", "consumer"), min_length=2)
    limit: int = Field(default=5, ge=1, le=10)


class IndexRequest(BaseModel):
    chunks: list[LegalChunk] = Field(min_length=1, max_length=500)


def _openai_compatible_generate(prompt: str) -> str:
    base_url = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    model = os.getenv("LLM_MODEL", "llama3.1")
    payload = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
    }).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    api_key = os.getenv("LLM_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers=headers,
        method="POST",
    )
    try:
        with urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
        return result["choices"][0]["message"]["content"]
    except (URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as exc:
        raise RuntimeError("Configured LLM endpoint could not answer") from exc


@lru_cache(maxsize=1)
def get_retriever() -> CitationAwareRetriever:
    reranker = None
    if os.getenv("RERANKER_ENABLED", "false").lower() in {"1", "true", "yes"}:
        reranker = make_cross_encoder_reranker()
    return CitationAwareRetriever(reranker=reranker)


@router.post("/search")
def search_sources(request: SearchRequest) -> dict:
    """Retrieve ranked legal passages for frontend preview and evaluation."""
    try:
        passages = get_retriever().search(
            request.query, state=request.state, domain=request.domain, limit=request.limit
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Legal source index is unavailable.") from exc
    return {
        "passages": [
            {**passage.model_dump(mode="json"), "citation_label": passage.citation_label}
            for passage in passages
        ],
        "sufficient_evidence": bool(passages),
    }


@router.post("/answer")
def answer_question(request: AnswerRequest) -> dict:
    """Generate a selected-language answer only after filtered official retrieval."""
    try:
        service = LegalRAGService(get_retriever(), _openai_compatible_generate)
        result = service.answer(
            request.question,
            state=request.state,
            domain=request.domain,
            language=request.language,
            confirmed_facts=request.confirmed_facts,
        )
        return result.model_dump(mode="json")
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Legal RAG service is unavailable.") from exc


@router.post("/index")
def index_official_chunks(request: IndexRequest) -> dict[str, int]:
    """Index LegalChunk records prepared by the official-source ingestion pipeline."""
    try:
        get_retriever().index(request.chunks)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Could not index legal passages.") from exc
    return {"indexed": len(request.chunks)}
