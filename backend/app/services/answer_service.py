
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables.
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing from the .env file."
    )


# Initialize Gemini client.
client = genai.Client(
    api_key=GEMINI_API_KEY
)


# Generative AI model.
GENERATION_MODEL = os.getenv(
    "GEMINI_GENERATION_MODEL",
    "gemini-3.8-flash"
)


def generate_answer(
    question: str,
    retrieved_results: list[dict]
) -> dict:
    """
    Generate an answer using retrieved document chunks.
    """

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not retrieved_results:
        return {
            "answer": (
                "I couldn't find relevant information "
                "in the uploaded documents to answer "
                "your question."
            ),
            "sources": []
        }

    # Build context from retrieved chunks.
    context_parts = []
    sources = []

    for result in retrieved_results:

        context_parts.append(
            f"""
            Source: {result['filename']}
            Page: {result['page_number']}
            Content:
            {result['text']}
            """
        )

        source = {
            "filename": result["filename"],
            "page_number": result["page_number"]
        }

        if source not in sources:
            sources.append(source)

    context = "\n\n".join(context_parts)

    # Construct the RAG prompt.
    prompt = f"""
    You are an AI-powered document assistant.

    Answer the user's question using ONLY the
    information provided in the context below.

    Instructions:
    1. Give a clear and accurate answer.
    2. Do not invent facts or use outside knowledge.
    3. If the context does not contain the answer,
       clearly say that the information was not found.
    4. Explain the answer in simple language.
    5. Do not mention information that is not supported
       by the retrieved context.

    CONTEXT:
    {context}

    USER QUESTION:
    {question}

    ANSWER:
    """

    # Generate the answer using Gemini.
    response = client.models.generate_content(
        model=GENERATION_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
        temperature=0.2,
        max_output_tokens=512
)
    )

    answer = response.text

    if not answer:
        raise RuntimeError(
            "Gemini did not generate an answer."
        )

    return {
        "answer": answer.strip(),
        "sources": sources
    }
