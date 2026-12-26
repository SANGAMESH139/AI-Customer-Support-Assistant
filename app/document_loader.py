
from pathlib import Path
from langchain_community.document_loaders import TextLoader


def load_documents():
    # Get project root directory
    BASE_DIR = Path(__file__).resolve().parent.parent
 
    # Define FAQ file path
    file_path = BASE_DIR / "data" / "company_faq.txt"

    # Load documents
    loader = TextLoader(str(file_path), encoding="utf-8")
    documents = loader.load()

    return documents


if __name__ == "__main__":
    documents = load_documents()

    print("\nDOCUMENT LOADING RESULTS")
    print("-" * 40)
    print(f"Total documents: {len(documents)}")

    for document in documents:
        print("\nDocument Content:")
        print(document.page_content)

        print("\nDocument Metadata:")
        print(document.metadata)

    print("-" * 40) 
