
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import chunk_text
from app.services.vector_db_service import store_chunks


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    try:
        pdf_bytes = await file.read()

        if not pdf_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty."
            )

        if len(pdf_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="PDF size must not exceed 10 MB."
            )

        # Step 1: Extract PDF text
        result = extract_text_from_pdf(pdf_bytes)

        extracted_pages = result["pages"]

        # Step 2: Divide text into chunks
        chunks = chunk_text(
            pages=extracted_pages,
            chunk_size=1000,
            chunk_overlap=200
        )

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No extractable text found in the PDF."
            )

        # Step 3: Generate embeddings and store in ChromaDB
        storage_result = store_chunks(
            chunks=chunks,
            filename=file.filename
        )

        return {
            "filename": file.filename,
            "message": "PDF processed and stored successfully.",
            "total_pages": result["total_pages"],
            "total_chunks": len(chunks),
            "stored_chunks": storage_result["stored_chunks"]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to process PDF: {str(e)}"
        )

    finally:
        await file.close()
