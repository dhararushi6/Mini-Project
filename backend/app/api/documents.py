"""HTTP endpoints for Person 3 document intelligence."""

import hashlib
import hmac
import os
from pathlib import Path
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from backend.app.schemas.documents import (
    ConfirmFactsRequest,
    DocumentAnalysisResponse,
)
from backend.app.services.document_intelligence.extractor import (
    DocumentProcessingError,
    extract_document,
)
from backend.app.services.document_intelligence.facts import extract_facts
from backend.app.services.document_intelligence.ledger import (
    list_confirmed_documents,
    save_confirmed_facts,
)

router = APIRouter(prefix="/documents", tags=["Document Intelligence"])

MAX_UPLOAD_BYTES = 15 * 1024 * 1024


def ledger_owner(auth: HTTPAuthorizationCredentials = Depends(HTTPBearer())) -> str:
    digest = hashlib.sha256(auth.credentials.encode()).hexdigest()
    allowed = os.getenv("LEDGER_TOKEN_HASHES", "").split(",")
    if not any(hmac.compare_digest(digest, key.strip()) for key in allowed):
        raise HTTPException(403, "Ledger access denied")
    return digest


@router.post("/analyze", response_model=DocumentAnalysisResponse)
async def analyze_document(
    file: UploadFile = File(..., description="PDF, PNG, JPG, or JPEG document"),
    ocr_language: str = Form(default="eng"),
):
    """Extract text and candidate facts without persisting the uploaded original."""
    filename = Path(file.filename or "uploaded_document").name
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()

    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File is too large. Maximum upload size is 15 MB.",
        )

    try:
        extracted = extract_document(filename, content, ocr_language)
    except DocumentProcessingError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    facts = extract_facts(extracted["text"], extracted["pages"])
    return {
        "document_id": uuid4(),
        "filename": filename,
        "page_count": extracted["page_count"],
        "extracted_text": extracted["text"],
        "pages": extracted["pages"],
        "extracted_facts": facts,
        "warnings": extracted["warnings"],
        "status": "awaiting_user_confirmation",
    }


@router.post("/confirm")
def confirm_document_facts(request: ConfirmFactsRequest, owner: str = Depends(ledger_owner)):
    """Persist only facts that the user has reviewed and submitted."""
    facts = [item.model_dump() for item in request.facts]
    return save_confirmed_facts(
        document_id=request.document_id,
        filename=request.filename,
        facts=facts,
        owner=owner,
    )


@router.get("/ledger")
def get_confirmed_fact_ledger(owner: str = Depends(ledger_owner)):
    """List documents and facts explicitly confirmed by users."""
    return {"documents": list_confirmed_documents(owner)}
