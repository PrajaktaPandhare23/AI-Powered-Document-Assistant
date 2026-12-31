
import re
from pathlib import Path
from io import BytesIO

import pymupdf
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation


# Store extracted images inside the backend folder.
BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_STORAGE_DIR = BASE_DIR / "extracted_images"


def create_document_folder(filename: str) -> Path:
    """
    Create a separate folder for each document.
    """

    document_name = Path(filename).stem

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        document_name
    )

    output_dir = IMAGE_STORAGE_DIR / safe_name

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    return output_dir


def save_image(
    image_bytes: bytes,
    output_dir: Path,
    image_index: int,
    unit_type: str,
    unit_number: int,
    extension: str
) -> dict:
    """
    Save an extracted image and return its metadata.
    """

    if not extension:
        extension = "png"

    extension = extension.lower().lstrip(".")

    image_name = (
        f"{unit_type}_{unit_number}"
        f"_image_{image_index}.{extension}"
    )

    image_path = output_dir / image_name

    image_path.write_bytes(image_bytes)

    return {
        "image_name": image_name,
        "image_path": str(image_path),
        "unit_type": unit_type,
        "unit_number": unit_number,
        "image_index": image_index
    }


def extract_pdf_images(
    file_bytes: bytes,
    output_dir: Path
) -> list[dict]:

    results = []

    document = pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    )

    try:
        for page_number, page in enumerate(
            document,
            start=1
        ):

            image_index = 1
            processed_xrefs = set()

            for image_info in page.get_images(
                full=True
            ):

                xref = image_info[0]

                # Avoid extracting the same image
                # reference repeatedly from a page.
                if xref in processed_xrefs:
                    continue

                processed_xrefs.add(xref)

                extracted = document.extract_image(xref)

                image_bytes = extracted["image"]
                extension = extracted["ext"]

                metadata = save_image(
                    image_bytes,
                    output_dir,
                    image_index,
                    "page",
                    page_number,
                    extension
                )

                results.append(metadata)

                image_index += 1

    finally:
        document.close()

    return results


def extract_powerpoint_images(
    file_bytes: bytes,
    output_dir: Path
) -> list[dict]:

    results = []

    presentation = Presentation(
        BytesIO(file_bytes)
    )

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1
    ):

        image_index = 1

        for shape in slide.shapes:

            if shape.shape_type == 13:

                image = shape.image

                metadata = save_image(
                    image.blob,
                    output_dir,
                    image_index,
                    "slide",
                    slide_number,
                    image.ext
                )

                results.append(metadata)

                image_index += 1

    return results


def extract_excel_images(
    file_bytes: bytes,
    output_dir: Path
) -> list[dict]:

    results = []

    workbook = load_workbook(
        BytesIO(file_bytes),
        data_only=False
    )

    try:
        for sheet_number, worksheet in enumerate(
            workbook.worksheets,
            start=1
        ):

            image_index = 1

            # OpenPyXL exposes worksheet images
            # through its _images collection.
            for image in worksheet._images:

                image_bytes = image._data()

                metadata = save_image(
                    image_bytes,
                    output_dir,
                    image_index,
                    "sheet",
                    sheet_number,
                    image.format
                )

                results.append(metadata)

                image_index += 1

    finally:
        workbook.close()

    return results


def extract_word_images(
    file_bytes: bytes,
    output_dir: Path
) -> list[dict]:

    results = []

    document = Document(
        BytesIO(file_bytes)
    )

    for image_index, shape in enumerate(
        document.inline_shapes,
        start=1
    ):

        image_part = document.part.related_parts[
            shape._inline.graphic.graphicData.pic.blipFill.blip.embed
        ]

        image_bytes = image_part.blob

        extension = image_part.content_type.split("/")[-1]

        metadata = save_image(
            image_bytes,
            output_dir,
            image_index,
            "document",
            1,
            extension
        )

        results.append(metadata)

    return results


def extract_document_images(
    filename: str,
    file_bytes: bytes
) -> dict:
    """
    Extract embedded images from supported documents.
    """

    if not file_bytes:
        raise ValueError("Document is empty.")

    extension = Path(filename).suffix.lower()

    output_dir = create_document_folder(filename)

    if extension == ".pdf":
        images = extract_pdf_images(
            file_bytes,
            output_dir
        )

    elif extension == ".pptx":
        images = extract_powerpoint_images(
            file_bytes,
            output_dir
        )

    elif extension == ".xlsx":
        images = extract_excel_images(
            file_bytes,
            output_dir
        )

    elif extension == ".docx":
        images = extract_word_images(
            file_bytes,
            output_dir
        )

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    return {
        "filename": filename,
        "total_images": len(images),
        "images": images
    }
