
import fitz


def extract_text_from_pdf(pdf_bytes: bytes):

    # Open PDF from uploaded file bytes
    pdf_document = fitz.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    try:
        if pdf_document.needs_pass:
            raise ValueError("Password-protected PDFs are not supported.")

        extracted_pages = []

        # Extract text from each page
        for page_number, page in enumerate(pdf_document, start=1):

            text = page.get_text("text")

            extracted_pages.append({
                "page_number": page_number,
                "text": text
            })

        return {
            "total_pages": len(pdf_document),
            "pages": extracted_pages
        }

    finally:
        pdf_document.close()
