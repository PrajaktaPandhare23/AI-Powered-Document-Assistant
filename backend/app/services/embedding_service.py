
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables from backend/.env
load_dotenv()

# Read Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from the .env file.")


# Create Gemini client
client = genai.Client(
    api_key=GEMINI_API_KEY
)


# Embedding model
EMBEDDING_MODEL = "gemini-embedding-001"


def generate_embeddings(
    texts: list[str],
    task_type: str = "RETRIEVAL_DOCUMENT"
) -> list[list[float]]:
    """
    Convert a list of text chunks into numerical vectors.
    """

    if not texts:
        return []

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=768
        )
    )

    return [
        embedding.values
        for embedding in response.embeddings
    ]
