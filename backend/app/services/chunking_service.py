
from typing import Any


def chunk_text(
    pages: list[dict[str, Any]],
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> list[dict[str, Any]]:

    if chunk_overlap >= chunk_size:
        raise ValueError("Chunk overlap must be smaller than chunk size.")

    chunks = []

    for page in pages:

        page_number = page["page_number"]
        text = page["text"].strip()

        if not text:
            continue

        start = 0
        chunk_index = 1

        while start < len(text):

            end = min(start + chunk_size, len(text))

            # Prefer ending at a word boundary.
            if end < len(text):
                boundary = text.rfind(" ", start, end)

                if boundary > start:
                    end = boundary

            chunk_content = text[start:end].strip()

            if chunk_content:
                chunks.append({
                    "id": f"page-{page_number}-chunk-{chunk_index}",
                    "text": chunk_content,
                    "metadata": {
                        "page_number": page_number
                    }
                })

                chunk_index += 1

            if end >= len(text):
                break

            start = max(start + 1, end - chunk_overlap)

    return chunks
