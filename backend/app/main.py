from fastapi import FastAPI

from backend.app.api.documents import router as documents_router

app = FastAPI(title="Regional Language Legal RAG")

app.include_router(documents_router, prefix="/api")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
