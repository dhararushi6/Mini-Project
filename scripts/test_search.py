
import os
import chromadb

from chromadb.utils.embedding_functions import (
    SentenceTransformerEmbeddingFunction
)

# Project paths
base_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

database_folder = os.path.join(
    base_folder, "5_Database", "chroma_db"
)

# Load embedding model
print("Loading BGE-M3 model...")

embedding_function = SentenceTransformerEmbeddingFunction(
    model_name="BAAI/bge-m3"
)

# Connect to existing ChromaDB
client = chromadb.PersistentClient(
    path=database_folder
)

collection = client.get_collection(
    name="legal_knowledge",
    embedding_function=embedding_function
)

print("Database connected successfully!")
print("Total chunks:", collection.count())

# Search function
while True:

    question = input("\nEnter your legal question (or type exit): ")

    if question.lower() == "exit":
        print("Search ended.")
        break

    results = collection.query(
        query_texts=[question],
        n_results=5
    )

    print("\n----- SEARCH RESULTS -----")

    if not results["documents"][0]:
        print("No relevant documents found.")
        continue

    for i, document in enumerate(results["documents"][0]):

        metadata = results["metadatas"][0][i]
        distance = results["distances"][0][i]

        print("\nResult:", i + 1)
        print("Legal Text:", document[:500])
        print("Act Name:", metadata.get("act_name"))
        print("Source File:", metadata.get("source_file"))
        print("Source URL:", metadata.get("source_url"))
        print("Distance:", distance)

print("\nThank you!")
