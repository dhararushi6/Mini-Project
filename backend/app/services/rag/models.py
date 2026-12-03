from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, field_validator


class LegalChunk(BaseModel):
    """A small, citable passage from a verified official Indian legal source."""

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
    distance: float | None = None
    rerank_score: float | None = None

    @property
    def citation_label(self) -> str:
        parts = [self.act_name or self.source_title]
        if self.section:
            parts.append(self.section)
        if self.page_number:
            parts.append(f"page {self.page_number}")
        return ", ".join(parts)


class Citation(BaseModel):
    label: str
    url: HttpUrl
    chunk_id: str


class RAGAnswer(BaseModel):
    answer: str
    language: Literal["en", "kn", "hi"] = "en"
    citations: list[Citation] = Field(default_factory=list)
    sufficient_evidence: bool
    safety_notice: str
    missing_information: list[str] = Field(default_factory=list)
