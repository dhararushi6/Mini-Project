from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, field_validator


class LegalChunk(BaseModel):
    """Indexed text linked to an official Indian source, pending review."""

    id: str
    text: str = Field(min_length=1)
    source_title: str = Field(min_length=1)
    source_url: HttpUrl
    act_name: str | None = None
    section: str | None = None
    state: str | None = None
    domain: str | None = None
    effective_date: str | None = None
    page_number: int | None = Field(default=None, ge=1)
    source_sha256: str | None = None
    checked_on: str | None = None
    text_kind: Literal["summary", "extracted", "unknown"] = "unknown"

    @field_validator("source_url")
    @classmethod
    def require_official_indian_domain(cls, value: HttpUrl) -> HttpUrl:
        host = value.host.lower().rstrip(".")
        if not (host.endswith(".gov.in") or host.endswith(".nic.in")):
            raise ValueError("source_url must use an official .gov.in or .nic.in domain")
        return value

    def metadata(self) -> dict[str, str | int]:
        return {
            key: value
            for key, value in {
                "source_title": self.source_title,
                "source_url": str(self.source_url),
                "act_name": self.act_name,
                "section": self.section,
                "state": self.state,
                "domain": self.domain,
                "effective_date": self.effective_date,
                "page_number": self.page_number,
                "source_sha256": self.source_sha256,
                "checked_on": self.checked_on,
                "text_kind": self.text_kind,
            }.items()
            if value is not None
        }


class RetrievedPassage(BaseModel):
    chunk_id: str
    text: str
    source_title: str
    source_url: HttpUrl
    act_name: str | None = None
    section: str | None = None
    state: str | None = None
    domain: str | None = None
    effective_date: str | None = None
    page_number: int | None = None
    text_kind: Literal["summary", "extracted", "unknown"] = "unknown"
    source_sha256: str | None = None
    distance: float | None = None
    checked_on: str | None = None
    rerank_score: float | None = None

    @property
    def citation_label(self) -> str:
        parts = [self.act_name or self.source_title]
        if self.checked_on:
            parts.append(f"text checked {self.checked_on}")
        if self.section:
            parts.append(self.section)
        if self.page_number:
            parts.append(f"page {self.page_number}")
        return ", ".join(parts)


class Citation(BaseModel):
    label: str
    url: HttpUrl
    chunk_id: str
    text: str = ""
    effective_date: str | None = None
    page_number: int | None = None
    text_kind: Literal["summary", "extracted", "unknown"] = "unknown"
    source_sha256: str | None = None


class RAGAnswer(BaseModel):
    answer: str
    language: Literal["en", "kn", "hi"] = "en"
    citations: list[Citation] = Field(default_factory=list)
    sufficient_evidence: bool
    verification_status: str = "not_independently_verified"
    safety_notice: str
    missing_information: list[str] = Field(default_factory=list)
    back_translation: str | None = None
    meaning_review_status: str = "not_checked"
    meaning_similarity: float | None = None
