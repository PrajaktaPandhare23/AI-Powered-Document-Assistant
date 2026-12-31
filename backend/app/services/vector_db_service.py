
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
    """
    Generate embeddings and store document chunks in ChromaDB.
    """

    if not chunks:
        raise ValueError("No text chunks available for storage.")

    # Extract text from chunks
    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    # Generate document embeddings
    embeddings = generate_embeddings(
        texts,
        task_type="RETRIEVAL_DOCUMENT"
    )

    # Generate unique IDs for each chunk
    ids = [
        f"{filename}-{chunk['id']}"
        for chunk in chunks
    ]

    # Prepare metadata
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


def search_documents(
    query: str,
    top_k: int = 3,
    filename: str | None = None
) -> dict:
    """
    Search for relevant document chunks using semantic similarity.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1 or top_k > 10:
        raise ValueError("top_k must be between 1 and 10.")

    # Check whether documents exist
    total_records = collection.count()

    if total_records == 0:
        return {
            "query": query,
            "total_results": 0,
            "results": []
        }

    # Generate embedding for the user's question
    query_embedding = generate_embeddings(
        [query],
        task_type="RETRIEVAL_QUERY"
    )[0]

    # Limit results to available records
    result_limit = min(top_k, total_records)

    # Search ChromaDB
    search_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=result_limit,
        where={"filename": filename} if filename else None,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    results = []

    if search_results["documents"]:
        for i, document in enumerate(search_results["documents"][0]):

            metadata = search_results["metadatas"][0][i]

            results.append({
                "text": document,
                "filename": metadata["filename"],
                "page_number": metadata["page_number"],
                "distance": search_results["distances"][0][i]
            })

    return {
        "query": query,
        "total_results": len(results),
        "results": results
    }
