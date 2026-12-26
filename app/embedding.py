
import os
from functools import lru_cache
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Load environment variables
load_dotenv()


@lru_cache(maxsize=2)
def get_embedding_model():

    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found in .env file")

    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=api_key,
        task_type="RETRIEVAL_DOCUMENT"
    )

    return embeddings


def embed_documents(chunks):

    if not chunks:
        raise ValueError("No document chunks provided")

    embedding_model = get_embedding_model()

    texts = [chunk.page_content for chunk in chunks]

    vectors = embedding_model.embed_documents(texts)

    print("\nEMBEDDING RESULTS")
    print("-" * 40)
    print(f"Total chunks embedded: {len(vectors)}")
    print(f"Embedding dimensions: {len(vectors[0])}")

    return vectors


if __name__ == "__main__":

    model = get_embedding_model()

    test_vector = model.embed_query(
        "How can I reset my account password?"
    )

    print("Gemini embedding test successful!")
    print(f"Embedding dimensions: {len(test_vector)}")
