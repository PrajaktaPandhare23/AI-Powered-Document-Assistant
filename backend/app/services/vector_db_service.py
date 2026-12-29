
from pathlib import Path

import chromadb

from app.services.embedding_service import generate_embeddings


# Store ChromaDB data inside the backend folder
BASE_DIR = Path(__file__).resolve().parents[2]
CHROMA_DB_PATH = BASE_DIR / "chroma_db"


# Create persistent ChromaDB client
client = chromadb.PersistentClient(
    path=str(CHROMA_DB_PATH)
)


# Create or access the document collection
collection = client.get_or_create_collection(
    name="document_chunks",
    metadata={"hnsw:space": "cosine"}
)



def store_chunks(
    chunks: list[dict],
    filename: str
) -> dict:

    if not chunks:
        raise ValueError("No text chunks available for storage.")

    texts = [chunk["text"] for chunk in chunks]

    embeddings = generate_embeddings(texts)

    ids = [
        f"{filename}-{chunk['id']}"
        for chunk in chunks
    ]

    metadatas = [
        {
            "filename": filename,
            "page_number": chunk["metadata"]["page_number"]
        }
        for chunk in chunks
    ]

    # Remove previous chunks belonging to this filename
    existing = collection.get(
        where={"filename": filename}
    )

    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    # Store the latest document chunks
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas
    )

    return {
        "filename": filename,
        "stored_chunks": len(chunks),
        "message": "Document chunks stored successfully in ChromaDB."
    }
