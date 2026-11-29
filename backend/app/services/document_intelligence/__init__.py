"""Document intelligence services for user-uploaded legal documents."""

from .extractor import DocumentProcessingError, extract_document
from .facts import extract_facts

__all__ = ["DocumentProcessingError", "extract_document", "extract_facts"]
