# ============================================================
# ACCESS CONTROL
# ============================================================

def check_account_access(
    requested_account_id: str,
    authenticated_account_id: str,
) -> bool:
    """
    Check whether the authenticated user can access
    the requested customer account.
    """

    if not authenticated_account_id:
        return False

    if not requested_account_id:
        return False

    return (
        requested_account_id
        == authenticated_account_id
    )


def deny_access(
    requested_account_id: str,
    authenticated_account_id: str,
) -> str:
    """
    Return a safe access-denied message.
    """

    return (
        "Access denied. "
        f"Account {authenticated_account_id} "
        "is not authorized to access information "
        f"belonging to {requested_account_id}."
    )