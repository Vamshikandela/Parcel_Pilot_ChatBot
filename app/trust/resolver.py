# ============================================================
# TRUST & RELIABILITY
# ============================================================

SOURCE_PRIORITY = {
    "Customer Agreement": 3,
    "Current Support Policy": 2,
    "Product Documentation": 1,
}


# ============================================================
# SOURCE PRIORITY
# ============================================================

def get_source_priority(source_type: str) -> int:
    """
    Higher number = higher authority.
    """

    return SOURCE_PRIORITY.get(
        source_type,
        0,
    )

# ============================================================
# PARSE DOCUMENT SEARCH RESULTS
# ============================================================

def parse_document_evidence(document_result: str):
    """
    Convert the existing document_search string output
    into structured evidence for the trust resolver.
    """

    if not document_result:
        return []

    if (
        document_result
        == "No relevant authoritative documents were found."
    ):
        return []

    evidence = []

    # Each retrieved document starts with "--- Source"
    sources = document_result.split("--- Source ")

    for source in sources:

        if not source.strip():
            continue

        source_type = "Unknown"
        content = ""

        # ----------------------------------------------------
        # Extract Type
        # ----------------------------------------------------

        for line in source.splitlines():

            if line.startswith("Type:"):
                source_type = line.split(
                    ":", 1
                )[1].strip()

            elif line.startswith("Content:"):
                content_started = True

        # ----------------------------------------------------
        # Extract Content
        # ----------------------------------------------------

        if "Content:" in source:

            content = source.split(
                "Content:",
                1
            )[1].strip()

        evidence.append(
            {
                "source_type": source_type,
                "content": content,
            }
        )

    return evidence
# ============================================================
# CONFLICT RESOLUTION
# ============================================================

def resolve_conflict(evidence_list):

    if not evidence_list:
        return {
            "status": "HUMAN_REVIEW",
            "decision": None,
            "conflict": False,
            "conflicting_sources": [],
            "confidence": 0.0,
            "reason": "No reliable evidence was provided.",
        }

    # Highest-authority source first
    ranked = sorted(
        evidence_list,
        key=lambda item: get_source_priority(
            item.get("source_type", "")
        ),
        reverse=True,
    )

    highest = ranked[0]

    # --------------------------------------------------------
    # Check whether the evidence contains an explicit
    # contradiction.
    #
    # For the current ParcelPilot use case, we handle the
    # cancellation-fee decision explicitly.
    # --------------------------------------------------------

    cancellation_positions = []

    for item in evidence_list:

        content = item.get(
            "content",
            ""
        ).lower()

        if (
            "no cancellation fee" in content
            or "no fee" in content
        ):
            cancellation_positions.append(
                ("NO_FEE", item)
            )

        elif (
            "cancellation fee" in content
            or "fee applies" in content
        ):
            cancellation_positions.append(
                ("FEE", item)
            )

    # --------------------------------------------------------
    # Genuine contradiction
    # --------------------------------------------------------

    decisions = {
        decision
        for decision, _ in cancellation_positions
    }

    if len(decisions) > 1:

        conflicting_sources = [
            item
            for _, item in cancellation_positions
        ]

        return {
            "status": "CONFLICT_RESOLVED",
            "decision": highest,
            "conflict": True,
            "conflicting_sources": conflicting_sources,
            "confidence": 0.90,
            "reason": (
                f"{highest.get('source_type')} "
                "has higher authority than the "
                "conflicting source."
            ),
        }

    # --------------------------------------------------------
    # Evidence is compatible
    # --------------------------------------------------------

    return {
        "status": "CONSISTENT",
        "decision": highest,
        "conflict": False,
        "conflicting_sources": [],
        "confidence": 0.95,
        "reason": (
            f"Evidence is consistent. "
            f"{highest.get('source_type')} "
            "was selected as the highest-authority source."
        ),
    }
    