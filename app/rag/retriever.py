from pathlib import Path

from langchain_community.vectorstores import FAISS

from app.rag.embeddings import get_embeddings


VECTORSTORE_DIR = Path("vectorstore")


def load_vectorstore():
    """Load the saved FAISS vector store."""

    if not VECTORSTORE_DIR.exists():
        raise FileNotFoundError(
            f"Vector store not found: {VECTORSTORE_DIR.resolve()}"
        )

    embeddings = get_embeddings()

    vectorstore = FAISS.load_local(
        str(VECTORSTORE_DIR),
        embeddings,
        allow_dangerous_deserialization=True,
    )

    return vectorstore


def search_documents(
    query: str,
    account_id: str | None = None,
    k: int = 4,
):
    """
    Search documents while respecting source reliability
    and customer-account scope.
    """

    vectorstore = load_vectorstore()

    # Retrieve more candidates first.
    candidates = vectorstore.similarity_search(
        query,
        k=10,
    )

    filtered_results = []

    for document in candidates:

        source_type = document.metadata.get("source_type")
        status = document.metadata.get("status")
        customer = document.metadata.get("customer")

        # ------------------------------------------------
        # 1. Never use deprecated policy for current answers
        # ------------------------------------------------
        if status == "deprecated":
            continue

        # ------------------------------------------------
        # 2. Customer agreements are account-specific
        # ------------------------------------------------
        if source_type == "customer_agreement":

            # If we don't know the account, don't use
            # customer-specific agreement.
            if account_id is None:
                continue

            # Agreement belongs to another customer.
            if customer != account_id:
                continue

        filtered_results.append(document)

    return filtered_results[:k]


def print_results(results):
    """Display retrieved sources for debugging."""

    print("\n========== SEARCH RESULTS ==========")

    for i, document in enumerate(results, start=1):

        print(f"\n--- Result {i} ---")

        print(
            "Source:",
            document.metadata.get("source_file")
        )

        print(
            "Type:",
            document.metadata.get("source_type")
        )

        print(
            "Status:",
            document.metadata.get("status")
        )

        print(
            "Authority:",
            document.metadata.get("authority")
        )

        print(
            "Customer:",
            document.metadata.get("customer")
        )

        print("\nContent:")
        print(document.page_content[:800])


def main():

    query = "Can Northstar cancel a BOOKED shipment without a fee?"

    # Northstar account from the agreement
    account_id = "ACCT-001"

    results = search_documents(
        query=query,
        account_id=account_id,
        k=4,
    )

    print_results(results)


if __name__ == "__main__":
    main()