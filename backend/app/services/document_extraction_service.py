
from io import BytesIO
from pathlib import Path

import pymupdf
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation

from app.services.pdf_service import extract_text_from_pdf


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".pptx",
    ".xlsx",
    ".docx"
}


def extract_from_powerpoint(file_bytes: bytes) -> dict:
    """Extract text from PowerPoint slides."""

    presentation = Presentation(BytesIO(file_bytes))

    pages = []

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1
    ):

        text_parts = []

        for shape in slide.shapes:

            if shape.has_text_frame:
                text_parts.append(shape.text)

            if shape.has_table:
                for row in shape.table.rows:
                    cells = [
                        cell.text.strip()
                        for cell in row.cells
                    ]
                    text_parts.append(" | ".join(cells))

        pages.append({
            "page_number": slide_number,
            "text": "\n".join(text_parts).strip(),
            "ocr_used": False
        })

    return {
        "total_pages": len(pages),
        "pages": pages
    }


def extract_from_excel(file_bytes: bytes) -> dict:
    """Extract text from Excel worksheets."""

    workbook = load_workbook(
        BytesIO(file_bytes),
        data_only=True,
        read_only=True
    )

    pages = []

    try:
        for sheet_number, worksheet in enumerate(
            workbook.worksheets,
            start=1
        ):

            rows = []

            for row in worksheet.iter_rows(values_only=True):

                values = [
                    str(value)
                    for value in row
                    if value is not None
                ]

                if values:
                    rows.append(" | ".join(values))

            pages.append({
                "page_number": sheet_number,
                "text": "\n".join(rows).strip(),
                "ocr_used": False
            })

    finally:
        workbook.close()

    return {
        "total_pages": len(pages),
        "pages": pages
    }


def extract_from_word(file_bytes: bytes) -> dict:
    """Extract text from Word documents."""

    document = Document(BytesIO(file_bytes))

    text_parts = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text_parts.append(paragraph.text)

    # Extract text from tables.
    for table in document.tables:
        for row in table.rows:

            cells = [
                cell.text.strip()
                for cell in row.cells
            ]

            text_parts.append(" | ".join(cells))

    return {
        "total_pages": 1,
        "pages": [
            {
                "page_number": 1,
                "text": "\n".join(text_parts).strip(),
                "ocr_used": False
            }
        ]
    }


def extract_document(
    filename: str,
    file_bytes: bytes
) -> dict:
    """
    Select the appropriate extraction service
    based on the uploaded file extension.
    """

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    if extension == ".pdf":
        return extract_text_from_pdf(file_bytes)

    if extension == ".pptx":
        return extract_from_powerpoint(file_bytes)

    if extension == ".xlsx":
        return extract_from_excel(file_bytes)

    if extension == ".docx":
        return extract_from_word(file_bytes)

    raise ValueError("Unable to extract document.")
