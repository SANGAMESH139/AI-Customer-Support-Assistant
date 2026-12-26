
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.document_loader import load_documents


def split_documents():

    # Load documents
    documents = load_documents()

    # Initialize text splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    # Split documents into chunks
    chunks = text_splitter.split_documents(documents)

    print("\nDOCUMENT SPLITTING RESULTS")
    print("-" * 40)
    print(f"Total chunks: {len(chunks)}")

    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i + 1}:")
        print(chunk.page_content)
        print(f"Metadata: {chunk.metadata}")

    return chunks


if __name__ == "__main__":
    split_documents()
