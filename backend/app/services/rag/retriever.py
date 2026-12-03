from __future__ import annotations

import os
from collections.abc import Callable
from typing import Any

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from .models import LegalChunk, RetrievedPassage


class CitationAwareRetriever:
    """Multilingual vector retrieval with state/domain filters and optional reranking."""

    def __init__(
        self,
        persist_directory: str | None = None,
        collection_name: str = "official_legal_sources",
        embedding_model: str | None = None,
        reranker: Callable[[str, list[RetrievedPassage]], list[RetrievedPassage]] | None = None,
    ) -> None:
        self.persist_directory = persist_directory or os.getenv(
            "VECTOR_DB_PATH", "data/processed/chroma"
        )
        self.embedding_model = embedding_model or os.getenv(
            "EMBEDDING_MODEL", "BAAI/bge-m3"
        )
        embedding_function = SentenceTransformerEmbeddingFunction(
            model_name=self.embedding_model
        )
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=embedding_function,
            metadata={"hnsw:space": "cosine"},
        )
        self.reranker = reranker

    def index(self, chunks: list[LegalChunk], batch_size: int = 64) -> None:
        """Upsert validated chunks in small batches; safe to repeat."""
        for start in range(0, len(chunks), batch_size):
            batch = chunks[start : start + batch_size]
            if batch:
                self.collection.upsert(
                    ids=[chunk.id for chunk in batch],
                    documents=[chunk.text for chunk in batch],
                    metadatas=[chunk.metadata() for chunk in batch],
                )

    def search(
        self,
        query: str,
        state: str | None = None,
        domain: str | None = None,
        limit: int = 5,
        candidate_limit: int | None = None,
    ) -> list[RetrievedPassage]:
        if not query.strip():
            return []
        limit = max(1, min(limit, 20))
        candidate_limit = max(limit, min(candidate_limit or limit * 4, 50))
        filters = [
            {key: {"$eq": value}}
            for key, value in {"state": state, "domain": domain}.items()
            if value
        ]
        where: dict[str, Any] | None = None
        if len(filters) == 1:
            where = filters[0]
        elif filters:
            where = {"$and": filters}

        result = self.collection.query(
            query_texts=[query],
            n_results=candidate_limit,
            where=where,
            include=["documents", "metadatas", "distances"],
        )
        passages: list[RetrievedPassage] = []
        ids = result.get("ids", [[]])[0]
        docs = result.get("documents", [[]])[0]
        metadata_rows = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        for chunk_id, text, metadata, distance in zip(ids, docs, metadata_rows, distances):
            if not text or not metadata or not metadata.get("source_url"):
                continue
            passages.append(
                RetrievedPassage(
                    chunk_id=chunk_id,
                    text=text,
                    source_title=metadata.get("source_title", "Official source"),
                    source_url=metadata["source_url"],
                    act_name=metadata.get("act_name"),
                    section=metadata.get("section"),
                    state=metadata.get("state"),
                    domain=metadata.get("domain"),
                    effective_date=metadata.get("effective_date"),
                    page_number=metadata.get("page_number"),
                    distance=distance,
                )
            )
        if self.reranker and passages:
            passages = self.reranker(query, passages)
        return passages[:limit]


def make_cross_encoder_reranker(
    model_name: str | None = None,
) -> Callable[[str, list[RetrievedPassage]], list[RetrievedPassage]]:
    """Load the multilingual cross-encoder only when reranking is enabled."""
    from sentence_transformers import CrossEncoder

    model = CrossEncoder(
        model_name or os.getenv("RERANKER_MODEL", "BAAI/bge-reranker-v2-m3")
    )

    def rerank(query: str, passages: list[RetrievedPassage]) -> list[RetrievedPassage]:
        scores = model.predict([(query, passage.text) for passage in passages])
        ranked = [
            passage.model_copy(update={"rerank_score": float(score)})
            for passage, score in zip(passages, scores)
        ]
        return sorted(ranked, key=lambda item: item.rerank_score or 0.0, reverse=True)

    return rerank
