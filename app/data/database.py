from pathlib import Path
import sqlite3

import pandas as pd


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

EXCEL_FILE = PROJECT_ROOT / "data" / "ParcelPilot_Assessment_Data.xlsx"

DATABASE_DIR = PROJECT_ROOT / "data"

DATABASE_FILE = DATABASE_DIR / "parcelpilot.db"


# ============================================================
# LOAD EXCEL INTO SQLITE
# ============================================================

def create_database():
    """
    Read the ParcelPilot Excel workbook and create
    a local SQLite database.
    """

    if not EXCEL_FILE.exists():
        raise FileNotFoundError(
            f"Excel file not found: {EXCEL_FILE}"
        )

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE)

    try:
        # Read structured data sheets
        accounts = pd.read_excel(
            EXCEL_FILE,
            sheet_name="accounts"
        )

        orders = pd.read_excel(
            EXCEL_FILE,
            sheet_name="orders"
        )

        tickets = pd.read_excel(
            EXCEL_FILE,
            sheet_name="tickets"
        )

        # Write tables to SQLite
        accounts.to_sql(
            "accounts",
            connection,
            if_exists="replace",
            index=False
        )

        orders.to_sql(
            "orders",
            connection,
            if_exists="replace",
            index=False
        )

        tickets.to_sql(
            "tickets",
            connection,
            if_exists="replace",
            index=False
        )

        print("SQLite database created successfully.")

        print(f"\nDatabase:")
        print(DATABASE_FILE)

        print("\nTables created:")
        print(" - accounts")
        print(" - orders")
        print(" - tickets")

        print("\nRow counts:")
        print(f"accounts: {len(accounts)}")
        print(f"orders:   {len(orders)}")
        print(f"tickets:  {len(tickets)}")

    finally:
        connection.close()


# ============================================================
# TEST DATABASE
# ============================================================

def test_database():
    """
    Verify that the SQLite database can be queried.
    """

    connection = sqlite3.connect(DATABASE_FILE)

    try:
        tables = pd.read_sql_query(
            """
            SELECT name
            FROM sqlite_master
            WHERE type='table'
            """,
            connection
        )

        print("\n========== DATABASE TABLES ==========")
        print(tables)

        print("\n========== SAMPLE ORDERS ==========")

        orders = pd.read_sql_query(
            """
            SELECT *
            FROM orders
            LIMIT 5
            """,
            connection
        )

        print(orders)

    finally:
        connection.close()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    create_database()

    test_database()