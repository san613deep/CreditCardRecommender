import json
import os
from pathlib import Path

from dotenv import load_dotenv
from pinecone import Pinecone

from app.embedding_utils import (
    generate_embedding,
    EMBEDDING_DIMENSION,
)

# Load environment variables
load_dotenv()

# Validate API keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from your .env file")

if not PINECONE_API_KEY:
    raise ValueError("PINECONE_API_KEY is missing from your .env file")

# Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index("credit-cards")

# Locate cards.json relative to the backend directory
BASE_DIR = Path(__file__).resolve().parents[1]
CARDS_FILE = BASE_DIR / "data" / "cards.json"

if not CARDS_FILE.exists():
    raise FileNotFoundError(f"Credit card data not found: {CARDS_FILE}")

# Load credit card data
with open(CARDS_FILE, "r", encoding="utf-8") as file:
    credit_cards = json.load(file)

print(f"Found {len(credit_cards)} credit cards.")

# Generate embeddings
vectors = []

for i, card in enumerate(credit_cards, start=1):
    print(f"Generating embedding {i}/{len(credit_cards)}: {card['name']}")

    embedding = generate_embedding(card)

    if len(embedding) != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Invalid embedding dimension for {card['name']}: {len(embedding)}"
        )

    vectors.append(
        {
            "id": card["name"].replace(" ", "_").lower(),
            "values": embedding,
            "metadata": card,
        }
    )

print(f"\nSuccessfully generated {len(vectors)} embeddings.")

# Upload vectors to Pinecone
print("Uploading vectors to Pinecone...")

response = index.upsert(vectors=vectors)

print("\nUpload completed successfully!")
print(f"Vectors uploaded: {response.upserted_count}")

# Verify Pinecone index
stats = index.describe_index_stats()

print(f"Total vectors in Pinecone: {stats.total_vector_count}")
