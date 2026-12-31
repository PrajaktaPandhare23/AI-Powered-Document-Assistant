
from io import BytesIO
from pathlib import Path

import pymupdf
import pytesseract

from PIL import Image, ImageEnhance


PDF_PATH = Path(r"D:\DAA\Chapter 1 Point 1.pdf")

pytesseract.pytesseract.tesseract_cmd = (
    r"D:\Tesseract-OCR\tesseract.exe"
)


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


def is_possible_table_image(
    image_rect,
    page_rect
) -> bool:

    image_width = image_rect.width
    image_height = image_rect.height

    page_width = page_rect.width
    page_height = page_rect.height

    if image_width < page_width * 0.50:
        return False

    if image_height < page_height * 0.30:
        return False

    return True


def detect_grid_lines(
    image: Image.Image,
    threshold: int = 225,
    coverage: float = 0.55
) -> tuple[list[int], list[int]]:

    image = image.convert("L")

    width, height = image.size
    pixels = image.load()

    vertical_positions = []
    horizontal_positions = []

    # Detect vertical borders.
    for x in range(width):

        dark_pixels = sum(
            1
            for y in range(height)
            if pixels[x, y] < threshold
        )

        if dark_pixels / height >= coverage:
            vertical_positions.append(x)

    # Detect horizontal borders.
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

        # Remove suspiciously close boundaries.
        if gap < median_gap * 0.5:
            continue

        cleaned_lines.append(line)

    # Add the bottom edge if the final border
    # was not detected.
    if image_height - 1 - cleaned_lines[-1] > 5:
        cleaned_lines.append(image_height - 1)

    return cleaned_lines


def extract_table_cells(
    image: Image.Image
) -> list[list[str]]:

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
        raise ValueError(
            "Could not detect table columns."
        )

    if len(horizontal_lines) < 2:
        raise ValueError(
            "Could not detect table rows."
        )

    table_rows = []

    for row_index in range(
        len(horizontal_lines) - 1
    ):

        row = []

        for column_index in range(
            len(vertical_lines) - 1
        ):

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

            row.append(
                " ".join(cell_text.split())
            )

        # Ignore completely empty rows.
        if any(cell.strip() for cell in row):
            table_rows.append(row)

    return table_rows


def main():

    document = pymupdf.open(PDF_PATH)

    try:

        for page_number in [5, 8]:

            page = document[page_number - 1]

            print(
                f"\n========== PAGE {page_number} =========="
            )

            for image_info in page.get_images(full=True):

                xref = image_info[0]

                image_rects = page.get_image_rects(xref)

                if not image_rects:
                    continue

                image_rect = image_rects[0]

                if not is_possible_table_image(
                    image_rect,
                    page.rect
                ):

                    print(
                        f"Skipping unrelated image: "
                        f"XREF={xref}, "
                        f"Position={image_rect}"
                    )

                    continue

                image_data = document.extract_image(xref)

                image = Image.open(
                    BytesIO(image_data["image"])
                ).convert("RGB")

                print(
                    "\nTable candidate:",
                    "XREF:", xref,
                    "Dimensions:", image.size
                )

                try:

                    table_rows = extract_table_cells(
                        image
                    )

                    print("\nExtracted table:")

                    for row in table_rows:
                        print(row)

                except ValueError as error:

                    print(
                        "Table extraction failed:",
                        error
                    )

    finally:
        document.close()


if __name__ == "__main__":
    main()
