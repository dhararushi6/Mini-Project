from fastapi import FastAPI

app = FastAPI(
    title="Regional Language Legal RAG",
    description="Legal Document Question Answering System",
    version="1.0"
)

@app.get("/")
def home():
    return {
        "message": "Regional Language Legal RAG Backend is Running!"
    }

@app.get("/health")
def health():
    return {"status": "OK"}