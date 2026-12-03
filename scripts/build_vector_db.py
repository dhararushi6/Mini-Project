
# Read metadata CSV

document_metadata = {}
import os
import json
import csv
import chromadb

from chromadb.utils.embedding_functions import (
    SentenceTransformerEmbeddingFunction
)

# Project paths
base_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

chunks_folder = os.path.join(base_folder, "4_Chunks")

database_folder = os.path.join(
    base_folder, "5_Database", "chroma_db"
)

metadata_file = os.path.join(
    chunks_folder, "metadata.csv"
)
# Read metadata CSV
document_metadata = {}

with open(metadata_file, "r", encoding="utf-8-sig", newline="") as file:

    reader = csv.DictReader(file, skipinitialspace=True)

    print("CSV columns:", reader.fieldnames)

    for row in reader:

        if not row.get("filename"):
            continue

        clean_row = {
            key.strip(): value.strip() if isinstance(value, str) else ""
            for key, value in row.items()
            if key is not None
        }

        key = os.path.splitext(clean_row["filename"])[0].lower()

        document_metadata[key] = clean_row

print("Metadata loaded successfully!")
print("Total documents:", len(document_metadata))
# Load embedding model
print("Loading BGE-M3 model...")

embedding_function = SentenceTransformerEmbeddingFunction(
    model_name="BAAI/bge-m3"
)

# Create ChromaDB
client = chromadb.PersistentClient(path=database_folder)

collection = client.get_or_create_collection(
    name="legal_knowledge",
    embedding_function=embedding_function
)
# Process JSON chunk files
for filename in os.listdir(chunks_folder):

    if not filename.endswith(".json"):
        continue

    with open(
        os.path.join(chunks_folder, filename),
        "r",
        encoding="utf-8"
    ) as file:

        chunks = json.load(file)

    for start in range(0, len(chunks), 100):

        batch = chunks[start:start + 100]

        ids = []
        documents = []
        metadatas = []

        for chunk in batch:

            source = chunk["source_file"]
            key = os.path.splitext(source)[0].lower()

            doc_meta = document_metadata.get(key, {})

            ids.append(chunk["chunk_id"])
            documents.append(chunk["chunk_text"])

            metadatas.append({
                "source_file": source,
                "act_name": doc_meta.get("act_name", "Unknown"),
                "act_number": doc_meta.get("act_number", "Unknown"),
                "jurisdiction": doc_meta.get("jurisdiction", "Unknown"),
                "enactment_date": doc_meta.get("enactment_date", ""),
                "source_url": doc_meta.get("source_url", "")
            })

        collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )

    print(filename, "stored successfully!")

print("All documents stored successfully!")
print("Total chunks:", collection.count())