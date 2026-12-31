from pathlib import Path

from app.services.document_table_service import (
    extract_document_tables
)


def test_tables(filename: str):

    file_path = Path(filename)

    result = extract_document_tables(
        filename=file_path.name,
        file_bytes=file_path.read_bytes()
    )

    print("\nFile:", result["filename"])
    print("Total tables:", result["total_tables"])

    for table in result["tables"]:

        print("\nTable:", table["table_name"])
        print("Location:", table["unit_type"], table["unit_number"])
        print("Columns:", table["columns"])

        for row in table["rows"]:
            print(row)


if __name__ == "__main__":

    test_tables(
        r"test_files\Database-Backups-Introduction-Factors-Types-and-Steps.pptx"
    )

    test_tables(
        r"test_files\sample.xlsx"
    )

    test_tables(
        r"test_files\sample.docx"
    )

    test_tables(
        r"D:\DAA\Chapter 1 Point 1.pdf"
    )