
from functools import lru_cache

from langchain_community.vectorstores import FAISS

from app.embedding import get_embedding_model


FAISS_INDEX_PATH = "vectorstore/faiss_index"


@lru_cache(maxsize=2)
def get_retriever():

    print("Loading Gemini embedding model...")

    embedding_model = get_embedding_model()

    print("Loading FAISS vector database...")

    vector_store = FAISS.load_local(
        FAISS_INDEX_PATH,
        embedding_model,
        allow_dangerous_deserialization=True
    )

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 2}
    )

    return retriever


def search_faq(question):

    retriever = get_retriever()

    results = retriever.invoke(question)

    print("\nRETRIEVAL RESULTS")
    print("-" * 40)

    for i, document in enumerate(results):

        print(f"\nResult {i + 1}:")
        print(document.page_content)
        print(f"Metadata: {document.metadata}")

    return results


if __name__ == "__main__":

    question = "How can I check my order status?"

    search_faq(question)
