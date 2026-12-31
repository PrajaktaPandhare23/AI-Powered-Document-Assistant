
import time
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel, Field

from app.services.document_extraction_service import extract_document
from app.services.document_image_service import extract_document_images
from app.services.document_table_service import extract_document_tables
from app.services.image_service import extract_text_from_image

from app.services.chunking_service import chunk_text
from app.services.answer_service import generate_answer

from app.services.vector_db_service import (
    store_chunks,
    search_documents
)


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".pptx",
    ".xlsx",
    ".docx"
}

MAX_FILE_SIZE = 10 * 1024 * 1024


class AskRequest(BaseModel):

    question: str = Field(
        min_length=1,
        description="Question asked by the user"
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of relevant chunks to retrieve"
    )

    filename: str | None = Field(
        default=None,
        description="Optional document filename to search"
    )


def append_content_to_page(
    pages: list,
    unit_number: int,
    content: str
):
    """Append additional extracted content to its source unit."""

    if not content.strip():
        return

    page_index = unit_number - 1

    if 0 <= page_index < len(pages):
        existing_text = pages[page_index]["text"]

        pages[page_index]["text"] = (
            existing_text + "\n\n" + content
        ).strip()


def format_table_for_rag(table: dict) -> str:
    """Convert a structured table into searchable text."""

    lines = [
        f"Table: {table['table_name']}",
        (
            f"Source: {table['unit_type']} "
            f"{table['unit_number']}"
        ),
        "Columns: " + " | ".join(table["columns"])
    ]

    for row in table["rows"]:
        lines.append(" | ".join(row))

    return "\n".join(lines)


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    try:
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is missing."
            )

        extension = Path(file.filename).suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Unsupported file format. "
                    "Allowed formats: PDF, PPTX, XLSX and DOCX."
                )
            )

        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded document is empty."
            )

        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Document size must not exceed 10 MB."
            )

        # Step 1: Extract document text.
        extraction_result = extract_document(
            filename=file.filename,
            file_bytes=file_bytes
        )

        extracted_pages = extraction_result["pages"]

        # Step 2: Extract structured tables.
        table_result = extract_document_tables(
            filename=file.filename,
            file_bytes=file_bytes
        )

        for table in table_result["tables"]:
            table_text = format_table_for_rag(table)

            append_content_to_page(
                extracted_pages,
                table["unit_number"],
                table_text
            )

        # Step 3: Extract embedded images.
        image_result = extract_document_images(
            filename=file.filename,
            file_bytes=file_bytes
        )

        image_ocr_count = 0
        image_ocr_errors = []

        # Step 4: Perform OCR on extracted images.
        for image in image_result["images"]:

            try:
                image_path = Path(image["image_path"])

                image_bytes = image_path.read_bytes()

                ocr_result = extract_text_from_image(
                    image_bytes
                )

                image_text = ocr_result["text"]

                if image_text:
                    image_content = (
                        f"Image OCR content from "
                        f"{image['unit_type']} "
                        f"{image['unit_number']}:\n"
                        f"{image_text}"
                    )

                    append_content_to_page(
                        extracted_pages,
                        image["unit_number"],
                        image_content
                    )

                    image_ocr_count += 1

            except Exception as error:
                image_ocr_errors.append(
                    f"Image {image['image_name']}: {str(error)}"
                )

        # Step 5: Create searchable text chunks.
        chunks = chunk_text(
            pages=extracted_pages,
            chunk_size=1000,
            chunk_overlap=200
        )

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail=(
                    "No searchable text was extracted "
                    "from the uploaded document."
                )
            )

        # Step 6: Generate embeddings and store in ChromaDB.
        storage_result = store_chunks(
            chunks=chunks,
            filename=file.filename
        )

        return {
            "filename": file.filename,
            "message": "Document processed and stored successfully.",
            "total_pages": extraction_result["total_pages"],
            "total_chunks": len(chunks),
            "stored_chunks": storage_result["stored_chunks"],
            "total_tables": table_result["total_tables"],
            "total_images": image_result["total_images"],
            "images_ocr_processed": image_ocr_count,
            "image_ocr_errors": image_ocr_errors
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to process document: {str(error)}"
        )

    finally:
        await file.close()


@router.get("/search")
def search_document(
    query: str,
    top_k: int = 3,
    filename: str | None = None
):

    if not query.strip():
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty."
        )

    if top_k < 1 or top_k > 10:
        raise HTTPException(
            status_code=400,
            detail="top_k must be between 1 and 10."
        )

    try:
        return search_documents(
            query=query,
            top_k=top_k,
            filename=filename
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(error)}"
        )


@router.post("/ask")
def ask_document(request: AskRequest):

    try:
        total_start = time.perf_counter()

        print(
            "\n========== RAG REQUEST STARTED ==========",
            flush=True
        )

        retrieval_start = time.perf_counter()

        print(
            "1. Starting document retrieval...",
            flush=True
        )

        search_result = search_documents(
            query=request.question,
            top_k=request.top_k,
            filename=request.filename
        )

        retrieved_chunks = search_result["results"]

        retrieval_time = (
            time.perf_counter() - retrieval_start
        )

        print(
            f"2. Retrieval completed in {retrieval_time:.2f} seconds.",
            flush=True
        )

        generation_start = time.perf_counter()

        print(
            "3. Starting Gemini answer generation...",
            flush=True
        )

        answer_result = generate_answer(
            question=request.question,
            retrieved_results=retrieved_chunks
        )

        generation_time = (
            time.perf_counter() - generation_start
        )

        print(
            f"4. Gemini generation completed in {generation_time:.2f} seconds.",
            flush=True
        )

        total_time = time.perf_counter() - total_start

        print(
            f"5. Total processing time: {total_time:.2f} seconds.",
            flush=True
        )

        print(
            "========== RAG REQUEST COMPLETED ==========\n",
            flush=True
        )

        return {
            "question": request.question,
            "answer": answer_result["answer"],
            "sources": answer_result["sources"],
            "retrieved_chunks": len(retrieved_chunks),
            "processing_time": {
                "retrieval_seconds": round(retrieval_time, 2),
                "generation_seconds": round(generation_time, 2),
                "total_seconds": round(total_time, 2)
            }
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate answer: {str(error)}"
        )
