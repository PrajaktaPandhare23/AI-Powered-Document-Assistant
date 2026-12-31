
from pathlib import Path
import pymupdf

PDF_PATH = Path(r"D:\DAA\Chapter 1 Point 1.pdf")

OUTPUT_DIR = Path("extracted_images/pdf_table_debug")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

document = pymupdf.open(PDF_PATH)

try:
    for page_number in [5, 8]:

        page = document[page_number - 1]

        print(f"\n========== PAGE {page_number} ==========")

        for image_info in page.get_images(full=True):

            xref = image_info[0]

            image_data = document.extract_image(xref)

            image_bytes = image_data["image"]
            extension = image_data["ext"]

            image_path = OUTPUT_DIR / (
                f"page_{page_number}_image_{xref}.{extension}"
            )

            image_path.write_bytes(image_bytes)

            print("XREF:", xref)
            print("Dimensions:",
                  image_data["width"],
                  "x",
                  image_data["height"])
            print("Saved:", image_path)

finally:
    document.close()
