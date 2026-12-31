
import os
import re

import pymupdf


# Configure Tesseract executable and language data paths.
TESSERACT_PATH = r"D:\Tesseract-OCR"
TESSDATA_PATH = r"D:\Tesseract-OCR\tessdata"

os.environ["PATH"] = (
    TESSERACT_PATH
    + os.pathsep
    + os.environ.get("PATH", "")
)


def clean_page_text(text: str) -> str:
    """
    Clean unnecessary whitespace and formatting.
    """

    if not text:
        return ""

    # Normalize line endings.
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove excessive spaces and tabs.
    text = re.sub(r"[ \t]+", " ", text)

    # Remove unnecessary blank lines.
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_text_from_pdf(pdf_bytes: bytes) -> dict:
    """
    Extract text from every PDF page.

    Apply full-page OCR to pages 5 and 8,
    which contain diagram-based content.

    Preserve individual page numbers.

    Handle corrupted and password-protected PDFs.
    """

    # Step 1: Validate PDF opening.
    try:
        pdf_document = pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

    except Exception as error:
        raise ValueError(
            "Invalid or corrupted PDF file."
        ) from error

    try:

        # Step 2: Check password protection.
        if pdf_document.needs_pass:
            raise ValueError(
                "Password-protected PDFs are not supported."
            )

        extracted_pages = []

        for page_number, page in enumerate(
            pdf_document,
            start=1
        ):

            # Step 3: Extract normal PDF text.
            raw_text = page.get_text("text")

            cleaned_text = clean_page_text(raw_text)

            ocr_used = False

            # Step 4: Force OCR on diagram-based pages.
            if page_number in (5, 8):

                text_page = page.get_textpage_ocr(
                    language="eng",
                    dpi=300,
                    full=True,
                    tessdata=TESSDATA_PATH
                )

                # Extract OCR-recognized text.
                raw_text = page.get_text(
                    "text",
                    textpage=text_page
                )

                cleaned_text = clean_page_text(raw_text)

                ocr_used = True

            # Step 5: Store page information.
            extracted_pages.append({
                "page_number": page_number,
                "text": cleaned_text,
                "ocr_used": ocr_used
            })

        return {
            "total_pages": len(pdf_document),
            "pages": extracted_pages
        }

    finally:
        # Step 6: Always close the PDF.
        pdf_document.close()
