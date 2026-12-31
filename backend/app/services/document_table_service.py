
from io import BytesIO
from pathlib import Path

import pymupdf
import pytesseract

from PIL import Image, ImageEnhance

from docx import Document
from openpyxl import load_workbook
from pptx import Presentation


# Tesseract OCR configuration
pytesseract.pytesseract.tesseract_cmd = (
    r"D:\Tesseract-OCR\tesseract.exe"
)


def clean_cell(value) -> str:
    """Convert table cell values into clean strings."""

    if value is None:
        return ""

    return str(value).strip()


def format_table(
    table_name: str,
    unit_type: str,
    unit_number: int,
    rows: list[list]
) -> dict | None:
    """Convert extracted rows into structured table data."""

    cleaned_rows = [
        [clean_cell(cell) for cell in row]
        for row in rows
    ]

    cleaned_rows = [
        row for row in cleaned_rows
        if any(cell for cell in row)
    ]

    if not cleaned_rows:
        return None

    columns = cleaned_rows[0]

    columns = [
        value if value else f"Column {index + 1}"
        for index, value in enumerate(columns)
    ]

    return {
        "table_name": table_name,
        "unit_type": unit_type,
        "unit_number": unit_number,
        "columns": columns,
        "rows": cleaned_rows[1:]
    }


# =====================================================
# PDF IMAGE TABLE EXTRACTION
# =====================================================

def group_nearby_positions(
    positions: list[int],
    tolerance: int = 3
) -> list[int]:

    if not positions:
        return []

    groups = [[positions[0]]]

    for position in positions[1:]:

        if position - groups[-1][-1] <= tolerance:
            groups[-1].append(position)

        else:
            groups.append([position])

    return [
        round(sum(group) / len(group))
        for group in groups
    ]


def detect_grid_lines(
    image: Image.Image,
    threshold: int = 225,
    coverage: float = 0.55
) -> tuple[list[int], list[int]]:
    """Detect horizontal and vertical table boundaries."""

    image = image.convert("L")

    width, height = image.size
    pixels = image.load()

    vertical_positions = []
    horizontal_positions = []

    for x in range(width):

        dark_pixels = sum(
            1
            for y in range(height)
            if pixels[x, y] < threshold
        )

        if dark_pixels / height >= coverage:
            vertical_positions.append(x)

    for y in range(height):

        dark_pixels = sum(
            1
            for x in range(width)
            if pixels[x, y] < threshold
        )

        if dark_pixels / width >= coverage:
            horizontal_positions.append(y)

    vertical_lines = group_nearby_positions(
        vertical_positions
    )

    horizontal_lines = group_nearby_positions(
        horizontal_positions
    )

    return vertical_lines, horizontal_lines


def clean_horizontal_boundaries(
    horizontal_lines: list[int],
    image_height: int
) -> list[int]:
    """Remove small unwanted horizontal boundary detections."""

    if len(horizontal_lines) < 2:
        return horizontal_lines

    gaps = [
        horizontal_lines[index]
        - horizontal_lines[index - 1]
        for index in range(1, len(horizontal_lines))
    ]

    sorted_gaps = sorted(gaps)

    median_gap = sorted_gaps[len(sorted_gaps) // 2]

    cleaned_lines = [horizontal_lines[0]]

    for line in horizontal_lines[1:]:

        gap = line - cleaned_lines[-1]

        if gap < median_gap * 0.5:
            continue

        cleaned_lines.append(line)

    if image_height - 1 - cleaned_lines[-1] > 5:
        cleaned_lines.append(image_height - 1)

    return cleaned_lines


def extract_table_cells(
    image: Image.Image
) -> list[list[str]]:
    """Extract individual table cells using OCR."""

    vertical_lines, horizontal_lines = detect_grid_lines(
        image
    )

    horizontal_lines = clean_horizontal_boundaries(
        horizontal_lines,
        image.height
    )

    print("Vertical boundaries:", vertical_lines)
    print("Horizontal boundaries:", horizontal_lines)

    if len(vertical_lines) < 2:
        raise ValueError("Could not detect table columns.")

    if len(horizontal_lines) < 2:
        raise ValueError("Could not detect table rows.")

    table_rows = []

    for row_index in range(len(horizontal_lines) - 1):

        row = []

        for column_index in range(len(vertical_lines) - 1):

            left = vertical_lines[column_index] + 4
            right = vertical_lines[column_index + 1] - 4

            top = horizontal_lines[row_index] + 4
            bottom = horizontal_lines[row_index + 1] - 4

            if right <= left or bottom <= top:
                row.append("")
                continue

            cell_image = image.crop(
                (left, top, right, bottom)
            )

            cell_image = cell_image.convert("L")

            cell_image = cell_image.resize(
                (
                    cell_image.width * 2,
                    cell_image.height * 2
                ),
                Image.Resampling.LANCZOS
            )

            cell_image = ImageEnhance.Contrast(
                cell_image
            ).enhance(1.5)

            cell_text = pytesseract.image_to_string(
                cell_image,
                lang="eng",
                config="--oem 3 --psm 6"
            )

            row.append(" ".join(cell_text.split()))

        table_rows.append(row)

    return [
        row
        for row in table_rows
        if any(cell.strip() for cell in row)
    ]


def is_possible_table_image(
    image_rect,
    page_rect
) -> bool:
    """Filter out small header/footer images."""

    image_width = image_rect.width
    image_height = image_rect.height

    page_width = page_rect.width
    page_height = page_rect.height

    if image_width < page_width * 0.5:
        return False

    if image_height < page_height * 0.3:
        return False

    return True


def extract_pdf_image_tables(
    document,
    page,
    page_number: int,
    starting_index: int
) -> list[dict]:
    """Extract tables embedded as raster images in PDF pages."""

    results = []

    processed_xrefs = set()
    table_index = starting_index

    for image_info in page.get_images(full=True):

        xref = image_info[0]

        if xref in processed_xrefs:
            continue

        processed_xrefs.add(xref)

        image_rects = page.get_image_rects(xref)

        if not image_rects:
            continue

        image_rect = image_rects[0]

        if not is_possible_table_image(
            image_rect,
            page.rect
        ):
            print(
                f"Skipping unrelated image: XREF={xref}, "
                f"Position={image_rect}"
            )
            continue

        try:

            image_data = document.extract_image(xref)

            image = Image.open(
                BytesIO(image_data["image"])
            ).convert("RGB")

            print(
                f"\nTable candidate: XREF={xref} "
                f"Dimensions={image.size}"
            )

            extracted_rows = extract_table_cells(image)

            formatted = format_table(
                table_name=f"PDF Image Table {table_index}",
                unit_type="page",
                unit_number=page_number,
                rows=extracted_rows
            )

            if formatted:
                results.append(formatted)
                table_index += 1

        except Exception as error:

            print(
                f"Unable to extract table from "
                f"image XREF={xref}: {error}"
            )

    return results


# =====================================================
# PDF TABLE EXTRACTION
# =====================================================

def extract_pdf_tables(
    file_bytes: bytes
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

            # First: detect native PDF tables.
            table_finder = page.find_tables()

            native_table_count = 0

            for table_index, table in enumerate(
                table_finder.tables,
                start=1
            ):

                extracted_rows = table.extract()

                formatted = format_table(
                    table_name=f"PDF Table {table_index}",
                    unit_type="page",
                    unit_number=page_number,
                    rows=extracted_rows
                )

                if formatted:
                    results.append(formatted)
                    native_table_count += 1

            # Second: detect tables embedded as images.
            image_tables = extract_pdf_image_tables(
                document=document,
                page=page,
                page_number=page_number,
                starting_index=native_table_count + 1
            )

            results.extend(image_tables)

    finally:
        document.close()

    return results


# =====================================================
# POWERPOINT TABLE EXTRACTION
# =====================================================

def extract_powerpoint_tables(
    file_bytes: bytes
) -> list[dict]:

    results = []

    presentation = Presentation(
        BytesIO(file_bytes)
    )

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1
    ):

        table_index = 1

        for shape in slide.shapes:

            if shape.has_table:

                extracted_rows = []

                for row in shape.table.rows:

                    extracted_rows.append([
                        cell.text
                        for cell in row.cells
                    ])

                formatted = format_table(
                    table_name=f"Slide Table {table_index}",
                    unit_type="slide",
                    unit_number=slide_number,
                    rows=extracted_rows
                )

                if formatted:
                    results.append(formatted)

                table_index += 1

    return results


# =====================================================
# EXCEL TABLE EXTRACTION
# =====================================================

def extract_excel_tables(
    file_bytes: bytes
) -> list[dict]:

    results = []

    workbook = load_workbook(
        BytesIO(file_bytes),
        data_only=False,
        read_only=False
    )

    try:

        for sheet_number, worksheet in enumerate(
            workbook.worksheets,
            start=1
        ):

            extracted_rows = [
                list(row)
                for row in worksheet.iter_rows(
                    values_only=True
                )
            ]

            formatted = format_table(
                table_name=worksheet.title,
                unit_type="sheet",
                unit_number=sheet_number,
                rows=extracted_rows
            )

            if formatted:
                results.append(formatted)

    finally:
        workbook.close()

    return results


# =====================================================
# WORD TABLE EXTRACTION
# =====================================================

def extract_word_tables(
    file_bytes: bytes
) -> list[dict]:

    results = []

    document = Document(
        BytesIO(file_bytes)
    )

    for table_number, table in enumerate(
        document.tables,
        start=1
    ):

        extracted_rows = []

        for row in table.rows:

            extracted_rows.append([
                cell.text
                for cell in row.cells
            ])

        formatted = format_table(
            table_name=f"Word Table {table_number}",
            unit_type="document",
            unit_number=1,
            rows=extracted_rows
        )

        if formatted:
            results.append(formatted)

    return results


# =====================================================
# MAIN DOCUMENT TABLE EXTRACTION
# =====================================================

def extract_document_tables(
    filename: str,
    file_bytes: bytes
) -> dict:
    """Extract structured tables from supported documents."""

    if not file_bytes:
        raise ValueError("Document is empty.")

    extension = Path(filename).suffix.lower()

    if extension == ".pdf":

        tables = extract_pdf_tables(file_bytes)

    elif extension == ".pptx":

        tables = extract_powerpoint_tables(file_bytes)

    elif extension == ".xlsx":

        tables = extract_excel_tables(file_bytes)

    elif extension == ".docx":

        tables = extract_word_tables(file_bytes)

    else:

        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    return {
        "filename": filename,
        "total_tables": len(tables),
        "tables": tables
    }
