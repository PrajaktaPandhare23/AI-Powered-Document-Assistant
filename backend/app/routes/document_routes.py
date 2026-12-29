
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import chunk_text


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    try:
        pdf_bytes = await file.read()

        # Validate empty file
        if not pdf_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty."
            )

        # Limit upload size to 10 MB
        if len(pdf_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="PDF size must not exceed 10 MB."
            )

        # Step 1: Extract text from PDF
        result = extract_text_from_pdf(pdf_bytes)

        extracted_pages = result["pages"]

        # Step 2: Divide extracted text into chunks
        chunks = chunk_text(
            pages=extracted_pages,
            chunk_size=1000,
            chunk_overlap=200
        )

        return {
            "filename": file.filename,
            "message": "PDF uploaded, extracted and chunked successfully.",
            "total_pages": result["total_pages"],
            "total_chunks": len(chunks),
            "chunks": chunks
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to process PDF: {str(e)}"
        )

    finally:
        await file.close()
