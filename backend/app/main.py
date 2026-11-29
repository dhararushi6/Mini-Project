from fastapi import FastAPI

from backend.app.api.rag import router as rag_router

app = FastAPI(
    title="Regional Language Legal RAG",
    description="Evidence-first consumer-law information for English and Kannada users.",
    version="0.2.0",
)
app.include_router(rag_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
