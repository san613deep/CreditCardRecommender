from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768


def generate_embedding(card: dict):
    """Generate an embedding for a credit card document."""

    card_text = f"""
    Name: {card["name"]}
    Issuer: {card["issuer"]}
    Joining Fee: {card["joining_fee"]}
    Annual Fee: {card["annual_fee"]}
    Reward Type: {card["reward_type"]}
    Reward Rate: {card["reward_rate"]}
    Eligibility: {card["eligibility"]}
    Perks: {card["special_perks"]}
    """

    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=card_text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=EMBEDDING_DIMENSION,
        ),
    )

    embedding = result.embeddings[0].values

    if len(embedding) != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, got {len(embedding)}"
        )

    return embedding


def generate_text_embedding(text: str):
    """Generate an embedding for a user's search preferences."""

    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=EMBEDDING_DIMENSION,
        ),
    )

    embedding = result.embeddings[0].values

    if len(embedding) != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, got {len(embedding)}"
        )

    return embedding
