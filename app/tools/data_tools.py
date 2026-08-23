from pathlib import Path
import sqlite3
from langchain_core.tools import tool
from app.security.access_control import (
    check_account_access,
    deny_access,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_FILE = (
    PROJECT_ROOT / "data" / "parcelpilot.db"
)


def get_connection():
    """Create a read-only connection to the ParcelPilot database."""

    if not DATABASE_FILE.exists():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_FILE}"
        )

    return sqlite3.connect(DATABASE_FILE)


@tool
def lookup_order(
    order_id: str,
    authenticated_account_id: str,
) -> str:    ##order sheet 
    """
    Look up a ParcelPilot order using its order ID.

    Use this tool when the user asks about shipment status,
    cancellation, pickup timing, fees, or carrier fault.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                order_id,
                account_id,
                carrier,
                status,
                booked_at,
                pickup_window_start,
                pickup_window_end,
                pickup_actual_at,
                shipment_fee_inr,
                carrier_fault,
                customer_fault,
                cancellation_requested_at,
                notes
            FROM orders
            WHERE order_id = ?
            """,
            (order_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return f"No order found for order ID: {order_id}"

        columns = [
            "order_id",
            "account_id",
            "carrier",
            "status",
            "booked_at",
            "pickup_window_start",
            "pickup_window_end",
            "pickup_actual_at",
            "shipment_fee_inr",
            "carrier_fault",
            "customer_fault",
            "cancellation_requested_at",
            "notes",
        ]

        result = dict(zip(columns, row))
            # ========================================================
    # ACCESS CONTROL
    # ========================================================

        if not check_account_access(
                result["account_id"],
                authenticated_account_id,
            ):
                return deny_access(
                    result["account_id"],
                    authenticated_account_id,
                )

        return str(result)

    finally:
                connection.close()



@tool
def lookup_account(
    account_id: str,
    authenticated_account_id: str,
) -> str:
    """
    Look up ParcelPilot account information.

    Access is restricted to the authenticated user's account.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                account_id,
                account_name,
                plan,
                status,
                csm,
                contract_file,
                premium_support,
                notes
            FROM accounts
            WHERE account_id = ?
            """,
            (account_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return (
                f"No account found for account ID: "
                f"{account_id}"
            )

        columns = [
            "account_id",
            "account_name",
            "plan",
            "status",
            "csm",
            "contract_file",
            "premium_support",
            "notes",
        ]

        result = dict(zip(columns, row))

        # ====================================================
        # ACCESS CONTROL
        # ====================================================

        if not check_account_access(
            result["account_id"],
            authenticated_account_id,
        ):
            return deny_access(
                result["account_id"],
                authenticated_account_id,
            )

        return str(result)

    finally:
        connection.close()
      
   

@tool
def lookup_ticket(
    ticket_id: str,
    authenticated_account_id: str,
) -> str: ## ticket 
    """
    Look up a ParcelPilot support ticket.

    Historical resolutions are returned as context only.
    They must not automatically be treated as authoritative policy.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                ticket_id,
                account_id,
                created_at,
                status,
                subject,
                description,
                channel,
                assigned_to,
                last_customer_message_at,
                historical_resolution
            FROM tickets
            WHERE ticket_id = ?
            """,
            (ticket_id,),
        )

        row = cursor.fetchone()

        if row is None:
            return f"No ticket found for ticket ID: {ticket_id}"

        columns = [
            "ticket_id",
            "account_id",
            "created_at",
            "status",
            "subject",
            "description",
            "channel",
            "assigned_to",
            "last_customer_message_at",
            "historical_resolution",
        ]

        result = dict(zip(columns, row))
        if not check_account_access(
                       result["account_id"],
                       authenticated_account_id,
                   ):
                       return deny_access(
                           result["account_id"],
                           authenticated_account_id,
                       )
           
        return str(result)
           
    finally:
                   connection.close()
                 