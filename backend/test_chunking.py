
from pathlib import Path

from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import chunk_text


pdf_path = Path(r"D:\DAA\Chapter 1 Point 1.pdf")

with open(pdf_path, "rb") as pdf_file:
    pdf_bytes = pdf_file.read()


# Extract PDF text
result = extract_text_from_pdf(pdf_bytes)


# Generate chunks
chunks = chunk_text(
    pages=result["pages"],
    chunk_size=1000,
    chunk_overlap=200
)


print("Chunking successful!")
print("Total pages:", result["total_pages"])
print("Total chunks:", len(chunks))


# Display all chunks
for chunk in chunks:

    print("\n" + "=" * 60)
    print("Chunk ID:", chunk["id"])
    print("Page:", chunk["metadata"]["page_number"])
    print("=" * 60)

    print(chunk["text"])
