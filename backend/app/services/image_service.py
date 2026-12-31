import os
from io import BytesIO

import pytesseract
from PIL import Image, ImageOps, ImageEnhance, ImageFilter


TESSERACT_PATH = r"D:\Tesseract-OCR\tesseract.exe"
TESSDATA_PATH = r"D:\Tesseract-OCR\tessdata"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

os.environ["TESSDATA_PREFIX"] = TESSDATA_PATH


def extract_text_from_image(
    image_bytes: bytes
) -> dict:

    if not image_bytes:
        raise ValueError("Image file is empty.")

    try:
        image = Image.open(
            BytesIO(image_bytes)
        )

        image = ImageOps.exif_transpose(image)
        image = ImageOps.grayscale(image)

        # Increase image resolution
        image = image.resize(
            (
                image.width * 2,
                image.height * 2
            ),
            Image.Resampling.LANCZOS
        )

        # Improve contrast and sharpness
        image = ImageEnhance.Contrast(image).enhance(2.0)
        image = ImageEnhance.Sharpness(image).enhance(2.0)

        image = image.filter(
            ImageFilter.SHARPEN
        )

        # OCR configuration
        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng",
            config="--oem 3 --psm 6"
        )

        return {
            "text": extracted_text.strip(),
            "ocr_used": True
        }

    except Exception as error:
        raise ValueError(
            f"Unable to process image: {error}"
        ) from error