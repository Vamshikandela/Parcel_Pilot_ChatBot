from langchain_core.tools import tool

from app.rag.retriever import search_documents
from app.security.access_control import (
    check_account_access,
    deny_access,
)


@tool
def document_search(
    query: str,
    account_id: str | None = None,
    authenticated_account_id: str | None = None,
) -> str: 
    """
    Search ParcelPilot policies, SOPs, product documentation,
    and customer agreements.

    Use account_id when the question relates to a specific
    customer account so that account-specific agreements
    can be scoped correctly.
    """
        # ========================================================
    # ACCESS CONTROL
    # ========================================================

    if account_id is not None:

        if not authenticated_account_id:
            return (
                "Access denied. "
                "Authenticated account context is required."
            )

        if not check_account_access(
            account_id,
            authenticated_account_id,
        ):
            return deny_access(
                account_id,
                authenticated_account_id,
            )


        
    results = search_documents(
        query=query,
        account_id=account_id,
        k=4,
    )

    if not results:
        return "No relevant authoritative documents were found."

    output = []

    for i, document in enumerate(results, start=1):

        source_file = document.metadata.get(
            "source_file",
            "Unknown",
        )

        source_type = document.metadata.get(
            "source_type",
            "Unknown",
        )

        status = document.metadata.get(
            "status",
            "Unknown",
        )

        authority = document.metadata.get(
            "authority",
            "Unknown",
        )

        customer = document.metadata.get(
            "customer",
            "Unknown",
        )

        content = document.page_content

        output.append(
            f"""
--- Source {i} ---
File: {source_file}
Type: {source_type}
Status: {status}
Authority: {authority}
Customer: {customer}

Content:
{content}
"""
        )

    return "\n".join(output)