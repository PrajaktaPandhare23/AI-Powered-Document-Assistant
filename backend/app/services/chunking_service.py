
import re
from typing import Any


def find_chunk_end(
    text: str,
    start: int,
    chunk_size: int
) -> int:
    """
    Find a suitable chunk ending position.

    Prefer paragraph boundaries, then sentence boundaries,
    then word boundaries.
    """

    target = min(start + chunk_size, len(text))

    if target == len(text):
        return target

    minimum = start + chunk_size // 2

    # Prefer paragraph boundaries.
    paragraph_end = text.rfind(
        "\n\n",
        minimum,
        target
    )

    if paragraph_end != -1:
        return paragraph_end

    # Prefer sentence boundaries.
    sentence_matches = list(
        re.finditer(
            r"[.!?](?:\s+|$)",
            text[start:target]
        )
    )

    if sentence_matches:
        sentence_end = (
            start + sentence_matches[-1].end()
        )

        if sentence_end >= minimum:
            return sentence_end

    # Fall back to a word boundary.
    word_end = text.rfind(
        " ",
        minimum,
        target
    )

    if word_end != -1:
        return word_end

    # No suitable boundary found.
    return target


def split_long_paragraph(
    paragraph: str,
    chunk_size: int
) -> list[str]:
    """
    Split a long paragraph into smaller pieces.

    Prefer sentence boundaries, then word boundaries.
    """

    if len(paragraph) <= chunk_size:
        return [paragraph]

    sentences = re.split(
        r"(?<=[.!?])\s+",
        paragraph
    )

    pieces = []
    current = ""

    for sentence in sentences:

        if len(sentence) > chunk_size:

            if current:
                pieces.append(current.strip())
                current = ""

            words = sentence.split()
            word_part = ""

            for word in words:

                candidate = (
                    f"{word_part} {word}".strip()
                )

                if len(candidate) <= chunk_size:
                    word_part = candidate

                else:
                    if word_part:
                        pieces.append(word_part)

                    word_part = word

            if word_part:
                current = word_part

            continue

        candidate = f"{current} {sentence}".strip()

        if len(candidate) <= chunk_size:
            current = candidate

        else:
            if current:
                pieces.append(current.strip())

            current = sentence

    if current:
        pieces.append(current.strip())

    return pieces


def chunk_text(
    pages: list[dict[str, Any]],
    chunk_size: int = 1000,
    chunk_overlap: int = 200
) -> list[dict[str, Any]]:
    """
    Create paragraph-aware chunks with actual overlap.

    Preserve the original page number for every chunk.
    Overlap is applied independently within each page.
    """

    if chunk_size <= 0:
        raise ValueError(
            "Chunk size must be greater than zero."
        )

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be non-negative "
            "and smaller than chunk size."
        )

    chunks = []

    for page in pages:

        page_number = page["page_number"]
        text = page["text"].strip()

        if not text:
            continue

        # Split text into paragraphs.
        paragraphs = re.split(
            r"\n\s*\n",
            text
        )

        paragraphs = [
            paragraph.strip()
            for paragraph in paragraphs
            if paragraph.strip()
        ]

        # Split paragraphs exceeding the chunk size.
        paragraph_parts = []

        for paragraph in paragraphs:
            paragraph_parts.extend(
                split_long_paragraph(
                    paragraph,
                    chunk_size
                )
            )

        # Combine paragraph parts into page text.
        page_text = "\n\n".join(paragraph_parts)

        start = 0
        chunk_index = 1

        while start < len(page_text):

            # Find the chunk ending position.
            end = find_chunk_end(
                text=page_text,
                start=start,
                chunk_size=chunk_size
            )

            chunk_content = page_text[start:end].strip()

            if chunk_content:

                chunks.append({
                    "id": (
                        f"page-{page_number}"
                        f"-chunk-{chunk_index}"
                    ),
                    "text": chunk_content,
                    "metadata": {
                        "page_number": page_number
                    }
                })

                chunk_index += 1

            # Stop when all page content is processed.
            if end >= len(page_text):
                break

            # Move backwards to create overlapping content.
            next_start = max(
                start + 1,
                end - chunk_overlap
            )

            # Prefer starting at a word boundary.
            while (
                next_start < end
                and not page_text[next_start].isspace()
            ):
                next_start += 1

            # Skip whitespace before the next chunk.
            while (
                next_start < len(page_text)
                and page_text[next_start].isspace()
            ):
                next_start += 1

            # Ensure forward progress.
            if next_start <= start:
                next_start = end

            start = next_start

    return chunks
