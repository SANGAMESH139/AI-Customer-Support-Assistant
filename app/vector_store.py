
import os
from langchain_community.vectorstores import FAISS

from app.text_splitter import split_documents
from app.embedding import get_embedding_model


FAISS_INDEX_PATH = "vectorstore/faiss_index"


def create_vector_store():

    print("\nSplitting documents...")
    chunks = split_documents()

    print(f"\nTotal chunks received: {len(chunks)}")

    print("\nInitializing Gemini embeddings...")
    embedding_model = get_embedding_model()

    print("\nCreating FAISS vector database...")

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embedding_model
    )

    os.makedirs("vectorstore", exist_ok=True)

    vector_store.save_local(FAISS_INDEX_PATH)

    print("\nFAISS DATABASE CREATED SUCCESSFULLY!")
    print(f"Stored chunks: {vector_store.index.ntotal}")
    print(f"Saved at: {FAISS_INDEX_PATH}")

    return vector_store


if __name__ == "__main__":
    create_vector_store()
