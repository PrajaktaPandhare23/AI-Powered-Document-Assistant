
from pathlib import Path

from app.services.pdf_service import extract_text_from_pdf


# PDF file location
pdf_path = Path(r"D:\DAA\Chapter 1 Point 1.pdf")


# Check whether the PDF exists
if not pdf_path.exists():
    raise FileNotFoundError(
        f"PDF file not found at: {pdf_path}"
    )


# Read PDF file as bytes
with open(pdf_path, "rb") as pdf_file:
    pdf_bytes = pdf_file.read()


# Extract and clean PDF text
result = extract_text_from_pdf(pdf_bytes)


# Display total pages
print("PDF extraction successful!")
print("Total pages:", result["total_pages"])


# Display extracted text from all pages
for page in result["pages"]:

    print("\n" + "=" * 50)
    print("Page:", page["page_number"])
    print("=" * 50)

    print(page["text"])
