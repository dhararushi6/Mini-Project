"""Request and response schemas for document intelligence."""

from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class ConfirmedFact(BaseModel):
    field: str = Field(min_length=1, max_length=120)
    value: str = Field(max_length=5000)
    source_page: int | None = Field(default=None, ge=1)


class ConfirmFactsRequest(BaseModel):
    document_id: UUID
    filename: str = Field(min_length=1, max_length=255)
    facts: list[ConfirmedFact] = Field(max_length=100)


class DocumentAnalysisResponse(BaseModel):
    document_id: UUID
    filename: str
    page_count: int
    extracted_text: str
    pages: list[dict[str, Any]]
    extracted_facts: list[dict[str, Any]]
    warnings: list[str]
    status: str = "awaiting_user_confirmation"
