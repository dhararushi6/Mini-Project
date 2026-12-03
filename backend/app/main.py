from fastapi import FastAPI

from backend.app.api.documents import router as documents_router
from backend.app.api.rag import router as rag_router

app = FastAPI(
    title="Regional Language Legal RAG",
    description="Evidence-first consumer-law information for English, Kannada, and Hindi users.",
    version="0.3.0",
)
app.include_router(rag_router)

app.include_router(documents_router, prefix="/api")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
