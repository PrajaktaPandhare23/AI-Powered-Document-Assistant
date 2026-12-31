from io import BytesIO

from PIL import Image, ImageDraw

from app.services.image_service import extract_text_from_image


# Create a blank white image
image = Image.new(
    "RGB",
    (1200, 400),
    color="white"
)

draw = ImageDraw.Draw(image)

# Add text to the image
draw.text(
    (50, 50),
    "AI POWERED DOCUMENT ASSISTANT",
    fill="black"
)

draw.text(
    (50, 150),
    "Algorithm analysis and complexity theory",
    fill="black"
)

draw.text(
    (50, 250),
    "Time Complexity: O(n)",
    fill="black"
)

# Convert image into bytes
image_buffer = BytesIO()

image.save(
    image_buffer,
    format="PNG"
)

image_bytes = image_buffer.getvalue()


# Perform OCR
result = extract_text_from_image(image_bytes)

print("\nExtracted Image Text:")
print("---------------------")
print(result["text"])

print("\nOCR Used:", result["ocr_used"])