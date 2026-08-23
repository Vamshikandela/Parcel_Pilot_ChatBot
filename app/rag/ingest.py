from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

from app.rag.embeddings import get_embeddings


DOCUMENTS_DIR = Path("data/documents")
VECTORSTORE_DIR = Path("vectorstore")


SOURCE_METADATA = {
    "01_Support_Policy_v3_CURRENT.pdf": {
        "source_type": "general_policy",
        "status": "current",
        "authority": 4,
        "customer": None,
    },
    "02_Support_Policy_v2_DEPRECATED.pdf": {
        "source_type": "general_policy",
        "status": "deprecated",
        "authority": 1,
        "customer": None,
    },
    "03_Cancellation_and_Service_Credit_SOP_v4.pdf": {
        "source_type": "sop",
        "status": "current",
        "authority": 4,
        "customer": None,
    },
    "04_Product_Operations_Guide_and_Known_Issues.pdf": {
        "source_type": "product_documentation",
        "status": "current",
        "authority": 3,
        "customer": None,
    },
    "05_Northstar_Logistics_Enterprise_Agreement.pdf": {
        "source_type": "customer_agreement",
        "status": "active",
        "authority": 5,
        "customer": "ACCT-001",
    },
    "06_LumenWorks_Service_Agreement.pdf": {
        "source_type": "customer_agreement",
        "status": "active",
        "authority": 5,
        "customer": "ACCT-002",
    },
}


def load_pdf_documents():
    documents = []

    pdf_files = sorted(DOCUMENTS_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in: {DOCUMENTS_DIR.resolve()}"
        )

    for pdf_file in pdf_files:
        print(f"Loading: {pdf_file.name}")

        loader = PyPDFLoader(str(pdf_file))
        pages = loader.load()

        metadata = SOURCE_METADATA.get(pdf_file.name)

        if metadata is None:
            raise ValueError(
                f"Metadata not defined for: {pdf_file.name}"
            )

        for page in pages:
            page.metadata.update(metadata)
            page.metadata["source_file"] = pdf_file.name

        documents.extend(pages)

    print(f"\nTotal pages loaded: {len(documents)}")

    return documents


def split_documents(documents):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
    )

    chunks = text_splitter.split_documents(documents)

    print(f"Total chunks created: {len(chunks)}")

    return chunks


def create_vectorstore(chunks):
    print("\nLoading embedding model...")

    embeddings = get_embeddings()

    print("Creating FAISS vector store...")

    vectorstore = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings,
    )

    VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)

    vectorstore.save_local(str(VECTORSTORE_DIR))

    print(
        f"FAISS vector store saved to: "
        f"{VECTORSTORE_DIR.resolve()}"
    )


def main():
    documents = load_pdf_documents()

    chunks = split_documents(documents)

    create_vectorstore(chunks)

    print("\nRAG ingestion completed successfully.")


if __name__ == "__main__":
    main()