
from pathlib import Path

from app.services.document_extraction_service import (
    extract_document
)


def test_document(filename: str):

    file_path = Path(filename)

    file_bytes = file_path.read_bytes()

    result = extract_document(
        filename=file_path.name,
        file_bytes=file_bytes
    )

    print("\nFile:", file_path.name)
    print("Total pages/slides/sheets:", result["total_pages"])

    for page in result["pages"]:
        print(
            f"\nPage/Slide/Sheet {page['page_number']}:"
        )
        print(page["text"][:500])


if __name__ == "__main__":

    test_document(
        r"D:\DAA\Chapter 1 Point 1.pdf"
    )

    test_document(
        r"D:\AI-Document-Assistant\backend\test_files\Database-Backups-Introduction-Factors-Types-and-Steps.pptx"
    )

    test_document(
        r"D:\AI-Document-Assistant\backend\test_files\sample.xlsx"
    )

    test_document(
        r"D:\AI-Document-Assistant\backend\test_files\sample.docx"
    )
