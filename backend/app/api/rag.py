from __future__ import annotations

import json
import os
from pathlib import Path
from queue import Empty, Queue
from threading import Event, Lock, Thread
from typing import Literal
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from backend.app.services.rag.retriever import CitationAwareRetriever, make_cross_encoder_reranker
from backend.app.services.rag.service import LegalRAGService

load_dotenv()

router = APIRouter(prefix="/rag", tags=["legal RAG"])


class AnswerRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    state: str = Field(default_factory=lambda: os.getenv("STATE", "Karnataka"), min_length=2)
    domain: str = Field(default_factory=lambda: os.getenv("LEGAL_DOMAIN", "consumer"), min_length=2)
    language: Literal["en", "kn", "hi"] = "en"
    confirmed_facts: list[str] = Field(default_factory=list, max_length=30)
    request_back_translation: bool = False


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)
    state: str = Field(default_factory=lambda: os.getenv("STATE", "Karnataka"), min_length=2)
    domain: str = Field(default_factory=lambda: os.getenv("LEGAL_DOMAIN", "consumer"), min_length=2)
    limit: int = Field(default=5, ge=1, le=10)


def _groq_generate(prompt: str) -> str:
    """Generate only after official retrieval, using Groq's OpenAI-compatible API."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured. Add it to .env before starting the API.")

    base_url = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1").rstrip("/")
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an evidence-only legal-information assistant. "
                        "Every legal statement must cite the provided passages using the "
                        "literal bracket format [Source 1], [Source 2], and so on. "
                        "Do not use another citation style."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.01,
        }
    ).encode("utf-8")
    request = Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "Regional-Legal-RAG/0.3",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
        return result["choices"][0]["message"]["content"]
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"Groq HTTP {exc.code}: {body}") from exc
    except (URLError, TimeoutError, KeyError, IndexError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Groq request failed: {exc}") from exc


_retriever: CitationAwareRetriever | None = None
_retriever_lock = Lock()


def get_retriever(*, local_files_only: bool = False) -> CitationAwareRetriever:
    """Initialize the shared model only once, even if startup and a request overlap."""
    global _retriever
    with _retriever_lock:
        if _retriever is None:
            reranker = None
            if os.getenv("RERANKER_ENABLED", "false").lower() in {"1", "true", "yes"}:
                reranker = make_cross_encoder_reranker()
            _retriever = CitationAwareRetriever(reranker=reranker, local_files_only=local_files_only)
        return _retriever


def prewarm_cached_retriever() -> None:
    """Warm an already-cached embedding model in the background; never download it."""
    if os.getenv("PREWARM_LOCAL_INDEX", "true").lower() in {"0", "false", "no"}:
        return
    if os.getenv("RERANKER_ENABLED", "false").lower() in {"1", "true", "yes"}:
        return
    model = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
    try:
        if not Path(model).is_dir():
            from huggingface_hub import try_to_load_from_cache

            config = try_to_load_from_cache(model, "config.json")
            weights = [try_to_load_from_cache(model, name) for name in ("model.safetensors", "pytorch_model.bin")]
            if not isinstance(config, str) or not any(isinstance(path, str) for path in weights):
                return
        get_retriever(local_files_only=True)
    except Exception:
        # A partial cache must not stop the backend or prevent a normal request.
        return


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
        service = LegalRAGService(get_retriever(), _groq_generate)
        result = service.answer(
            request.question,
            state=request.state,
            domain=request.domain,
            language=request.language,
            confirmed_facts=request.confirmed_facts,
            request_back_translation=request.request_back_translation,
        )
        return result.model_dump(mode="json")
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Legal RAG service is unavailable.") from exc


@router.post("/answer/stream")
def stream_answer(request: AnswerRequest) -> StreamingResponse:
    """Report progress without repeating retrieval or exposing unchecked answers."""
    events: Queue[dict | None] = Queue()
    disconnected = Event()

    class ClientDisconnected(BaseException):
        pass

    def progress(stage: str, answer=None) -> None:
        if disconnected.is_set():
            raise ClientDisconnected()
        event = {"stage": stage}
        if answer is not None:
            event["answer"] = answer.model_dump(mode="json")
        events.put(event)

    def work() -> None:
        try:
            progress("loading")
            service = LegalRAGService(get_retriever(), _groq_generate)
            result = service.answer(
                request.question, state=request.state, domain=request.domain,
                language=request.language, confirmed_facts=request.confirmed_facts,
                request_back_translation=request.request_back_translation, progress=progress,
            )
            progress("complete", result)
        except ClientDisconnected:
            pass
        except Exception:
            events.put({"stage": "error", "message": "Legal RAG service is unavailable."})
        finally:
            events.put(None)

    def generate():
        Thread(target=work, name="legal-answer", daemon=True).start()
        try:
            while True:
                try:
                    event = events.get(timeout=15)
                except Empty:
                    event = {"stage": "waiting"}
                if event is None:
                    break
                yield json.dumps(event, ensure_ascii=False) + "\n"
        finally:
            disconnected.set()

    return StreamingResponse(generate(), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})
