from pathlib import Path
import sqlite3
from collections import Counter
from datetime import datetime
import pandas as pd


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_FILE = PROJECT_ROOT / "data" / "parcelpilot.db"


# ============================================================
# DATABASE
# ============================================================

def get_connection():
    if not DATABASE_FILE.exists():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_FILE}"
        )

    return sqlite3.connect(DATABASE_FILE)


# ============================================================
# LOAD DATA
# ============================================================

def load_tickets():
    connection = get_connection()

    try:
        return pd.read_sql_query(
            "SELECT * FROM tickets",
            connection,
        )
    finally:
        connection.close()


def load_orders():
    connection = get_connection()

    try:
        return pd.read_sql_query(
            "SELECT * FROM orders",
            connection,
        )
    finally:
        connection.close()

# ============================================================
# DATASET SNAPSHOT
# ============================================================

DATASET_SNAPSHOT = datetime.strptime(
    "2026-08-16 11:00",
    "%Y-%m-%d %H:%M",
)


# ============================================================
# SLA RULES
# ============================================================

SLA_RULES = {
    # Customer-specific agreements
    "ACCT-001": {
        "P1": {
            "minutes": 15,
            "24x7": True,
        },
        "P2": {
            "minutes": 60,
            "24x7": True,
        },
        "P3": {
            "business_hours": 8,
        },
    },

    "ACCT-002": {
        "P1": {
            "business_hours": 2,
        },
        "P2": {
            "business_hours": 4,
        },
        "P3": {
            "business_days": 2,
        },
    },

    # Standard policy defaults
    "ENTERPRISE_DEFAULT": {
        "P1": {
            "minutes": 30,
            "24x7": True,
        },
        "P2": {
            "minutes": 120,
            "24x7": True,
        },
        "P3": {
            "business_days": 1,
        },
    },

    "GROWTH_DEFAULT": {
        "P1": {
            "business_hours": 2,
        },
        "P2": {
            "business_hours": 4,
        },
        "P3": {
            "business_days": 2,
        },
    },

    "STANDARD_DEFAULT": {
        "P1": {
            "business_hours": 4,
        },
        "P2": {
            "business_days": 1,
        },
        "P3": {
            "business_days": 2,
        },
    },
}


# ============================================================
# 1. RECURRING ISSUES
# ============================================================

def detect_recurring_issues(tickets):
    """
    Detect repeated issue themes using ticket subjects.
    """

    results = []

    subjects = tickets["subject"].fillna("").str.lower()

    issue_groups = {
        "Bulk upload failures": [
            "bulk upload",
            "csv",
        ],
        "Shipment creation failures": [
            "shipment creation",
        ],
        "SwiftShip BOOKED issue": [
            "swiftship",
            "booked",
        ],
        "Cancellation complaints": [
            "cancellation",
        ],
    }

    for issue_name, keywords in issue_groups.items():

        mask = subjects.apply(
            lambda subject: all(
                keyword in subject
                for keyword in keywords
            )
        )

        matching_tickets = tickets[mask]

        if len(matching_tickets) >= 2:

            results.append({
                "type": "Recurring Issue",
                "severity": "HIGH",
                "issue": issue_name,
                "ticket_count": len(matching_tickets),
                "tickets": matching_tickets[
                    "ticket_id"
                ].tolist(),
            })

    return results


# ============================================================
# 2. MULTI-CUSTOMER ISSUES
# ============================================================

def detect_multi_customer_issues(tickets):
    """
    Detect issues affecting multiple customer accounts.
    """

    results = []

    subjects = tickets["subject"].fillna("").str.lower()

    issue_groups = {
        "Bulk upload failures": [
            "bulk upload",
            "csv",
        ],
        "Shipment creation failures": [
            "shipment creation",
        ],
        "SwiftShip BOOKED issue": [
            "swiftship",
            "booked",
        ],
    }

    for issue_name, keywords in issue_groups.items():

        mask = subjects.apply(
            lambda subject: all(
                keyword in subject
                for keyword in keywords
            )
        )

        matching_tickets = tickets[mask]

        unique_accounts = (
            matching_tickets["account_id"]
            .dropna()
            .unique()
            .tolist()
        )

        if len(unique_accounts) >= 2:

            results.append({
                "type": "Multi-Customer Issue",
                "severity": "HIGH",
                "issue": issue_name,
                "customer_count": len(unique_accounts),
                "accounts": unique_accounts,
                "tickets": matching_tickets[
                    "ticket_id"
                ].tolist(),
            })

    return results


# ============================================================
# 3. ORDER ANOMALIES
# ============================================================

def detect_order_anomalies(orders):
    """
    Detect suspicious operational patterns.
    """

    results = []

    # Orders that are still BOOKED despite having
    # an actual pickup timestamp.
    anomaly = orders[
        (
            orders["status"]
            .fillna("")
            .str.upper()
            == "BOOKED"
        )
        &
        (
            orders["pickup_actual_at"]
            .notna()
        )
    ]

    for _, order in anomaly.iterrows():

        results.append({
            "type": "Order Anomaly",
            "severity": "HIGH",
            "issue": "Order remains BOOKED after pickup",
            "order_id": order["order_id"],
            "account_id": order["account_id"],
            "carrier": order["carrier"],
        })

    return results


# ============================================================
# 4. OPEN HIGH-RISK TICKETS
# ============================================================

def detect_open_risk_tickets(tickets):
    """
    Detect open tickets that appear operationally important.
    """

    results = []

    open_tickets = tickets[
        tickets["status"]
        .fillna("")
        .str.upper()
        .isin([
            "OPEN",
            "IN_PROGRESS",
            "PENDING",
        ])
    ]

    risk_keywords = [
        "exposure",
        "failing",
        "fails",
        "security",
        "urgent",
        "blocked",
    ]

    for _, ticket in open_tickets.iterrows():

        subject = str(
            ticket["subject"]
        ).lower()

        if any(
            keyword in subject
            for keyword in risk_keywords
        ):

            results.append({
                "type": "High-Risk Ticket",
                "severity": "HIGH",
                "ticket_id": ticket["ticket_id"],
                "account_id": ticket["account_id"],
                "issue": ticket["subject"],
            })

    return results

# ============================================================
# TICKET SEVERITY
# ============================================================

def determine_severity(ticket):
    """
    Determine severity using the current policy definitions.

    This is deterministic and evidence-based.
    """

    subject = str(
        ticket["subject"]
    ).lower()

    description = str(
        ticket["description"]
    ).lower()

    text = f"{subject} {description}"

    # P1: complete shipment creation outage
    if (
        "all shipment creation" in text
        or "every user" in text
        or "http 500" in text
    ):
        return "P1"

    # P1: suspected security incident
    if (
        "api key exposure" in text
        or "credential exposure" in text
        or "production api key" in text
        or "security incident" in text
    ):
        return "P1"

    # P2: major feature degradation
    if (
        "bulk upload" in text
        or "fails" in text
        or "failing" in text
    ):
        return "P2"

    # P3: questions / minor issues
    return "P3"







# ============================================================
# SLA DETECTION
# ============================================================

def detect_sla_risks(tickets, accounts):

    results = []

    account_lookup = (
        accounts
        .set_index("account_id")
        .to_dict("index")
    )

    for _, ticket in tickets.iterrows():

        if str(ticket["status"]).lower() not in {
            "open",
            "in_progress",
            "pending",
        }:
            continue

        account_id = ticket["account_id"]

        account = account_lookup.get(
            account_id
        )

        if not account:
            continue

        severity = determine_severity(
            ticket
        )

        plan = str(
            account["plan"]
        ).upper()

        # ----------------------------------------------------
        # Customer-specific SLA
        # ----------------------------------------------------

        if account_id in SLA_RULES:

            rules = SLA_RULES[
                account_id
            ]

            source = "Customer Agreement"

        # ----------------------------------------------------
        # Default plan SLA
        # ----------------------------------------------------

        else:

            rules = SLA_RULES[
                f"{plan}_DEFAULT"
            ]

            source = "Current Support Policy v3"

        sla = rules[severity]

        created_at = datetime.strptime(
            str(ticket["created_at"]),
            "%Y-%m-%d %H:%M",
        )

        elapsed_minutes = (
            DATASET_SNAPSHOT - created_at
        ).total_seconds() / 60

        # ----------------------------------------------------
        # Exact 24x7 SLA
        # ----------------------------------------------------

        if sla.get("24x7"):

            target_minutes = sla[
                "minutes"
            ]

            if elapsed_minutes >= target_minutes:

                results.append({
                    "type": "SLA Breach",
                    "severity": "CRITICAL",
                    "ticket_id": ticket["ticket_id"],
                    "account_id": account_id,
                    "issue": ticket["subject"],
                    "ticket_severity": severity,
                    "elapsed_minutes": round(
                        elapsed_minutes,
                        1,
                    ),
                    "target_minutes": target_minutes,
                    "source": source,
                    "status": "BREACHED",
                })

            elif (
                elapsed_minutes
                >= target_minutes * 0.8
            ):

                results.append({
                    "type": "SLA Risk",
                    "severity": "HIGH",
                    "ticket_id": ticket["ticket_id"],
                    "account_id": account_id,
                    "issue": ticket["subject"],
                    "ticket_severity": severity,
                    "elapsed_minutes": round(
                        elapsed_minutes,
                        1,
                    ),
                    "target_minutes": target_minutes,
                    "source": source,
                    "status": "APPROACHING",
                })

        # ----------------------------------------------------
        # Business-hour SLA
        # ----------------------------------------------------

        else:

            results.append({
                "type": "SLA Review Required",
                "severity": "MEDIUM",
                "ticket_id": ticket["ticket_id"],
                "account_id": account_id,
                "issue": ticket["subject"],
                "ticket_severity": severity,
                "sla_target": sla,
                "source": source,
                "status": (
                    "BUSINESS-HOUR "
                    "CALCULATION REQUIRED"
                ),
            })

    return results



# ============================================================
# 7. PRIORITY + RECOMMENDED ACTION
# ============================================================

def enrich_findings(findings):

    for finding in findings:

        finding_type = finding.get("type")
        severity = finding.get("severity")

        # ----------------------------------------------------
        # CRITICAL SLA BREACH
        # ----------------------------------------------------

        if finding_type == "SLA Breach":

            finding["priority"] = "IMMEDIATE"

            if (
                "API key" in finding.get("issue", "")
                or "exposure" in finding.get("issue", "").lower()
            ):
                finding["recommended_action"] = (
                    "Immediately escalate to the security/support team "
                    "and investigate possible credential exposure."
                )

            else:
                finding["recommended_action"] = (
                    "Immediately escalate to the support/operations team "
                    "because the SLA has been breached."
                )

        # ----------------------------------------------------
        # RECURRING ISSUE
        # ----------------------------------------------------

        elif finding_type == "Recurring Issue":

            finding["priority"] = "HIGH"

            finding["recommended_action"] = (
                "Investigate the common root cause and create a "
                "product/engineering follow-up if required."
            )

        # ----------------------------------------------------
        # MULTI-CUSTOMER ISSUE
        # ----------------------------------------------------

        elif finding_type == "Multi-Customer Issue":

            finding["priority"] = "HIGH"

            finding["recommended_action"] = (
                "Investigate the shared cause because multiple "
                "customer accounts are affected."
            )

        # ----------------------------------------------------
        # ORDER ANOMALY
        # ----------------------------------------------------

        elif finding_type == "Order Anomaly":

            finding["priority"] = "HIGH"

            finding["recommended_action"] = (
                "Investigate the order and carrier/product state "
                "before taking corrective action."
            )

        # ----------------------------------------------------
        # HIGH-RISK TICKET
        # ----------------------------------------------------

        elif finding_type == "High-Risk Ticket":

            finding["priority"] = "HIGH"

            finding["recommended_action"] = (
                "Review the ticket and investigate the issue "
                "as a priority."
            )

        # ----------------------------------------------------
        # BUSINESS-HOUR SLA
        # ----------------------------------------------------

        elif finding_type == "SLA Review Required":

            finding["priority"] = "MEDIUM"

            finding["recommended_action"] = (
                "Review the applicable business-hour SLA before "
                "marking the ticket as breached."
            )

        # ----------------------------------------------------
        # FALLBACK
        # ----------------------------------------------------

        else:

            finding["priority"] = (
                severity or "MEDIUM"
            )

            finding["recommended_action"] = (
                "Review the finding and determine "
                "whether further investigation is required."
            )

    return findings

# ============================================================
# RUN ALL DETECTIONS
# ============================================================
# ============================================================
# RUN ALL DETECTIONS
# ============================================================

def run_detection():

    tickets = load_tickets()
    orders = load_orders()

    # Load accounts for SLA resolution
    connection = get_connection()

    try:
        accounts = pd.read_sql_query(
            "SELECT * FROM accounts",
            connection,
        )
    finally:
        connection.close()

    # Store all findings
    findings = []

    # --------------------------------------------------------
    # 1. Recurring issues
    # --------------------------------------------------------

    findings.extend(
        detect_recurring_issues(tickets)
    )

    # --------------------------------------------------------
    # 2. Issues affecting multiple customers
    # --------------------------------------------------------

    findings.extend(
        detect_multi_customer_issues(tickets)
    )

    # --------------------------------------------------------
    # 3. Order anomalies
    # --------------------------------------------------------

    findings.extend(
        detect_order_anomalies(orders)
    )

    # --------------------------------------------------------
    # 4. High-risk tickets
    # --------------------------------------------------------

    findings.extend(
        detect_open_risk_tickets(tickets)
    )

    # --------------------------------------------------------
    # 5. SLA risks / breaches
    # --------------------------------------------------------

    findings.extend(
        detect_sla_risks(
            tickets,
            accounts,
        )
    )

    # --------------------------------------------------------
    # 6. Add priority + recommended action
    # --------------------------------------------------------

    findings = enrich_findings(
        findings
    )

    return findings

# ============================================================
# DISPLAY RESULTS
# ============================================================

def print_findings(findings):

    print("\n")
    print("=" * 70)
    print("PARCELPILOT PROACTIVE ISSUE DETECTION")
    print("=" * 70)

    if not findings:

        print("\nNo issues detected.")

        return

    for index, finding in enumerate(
        findings,
        start=1,
    ):

        print(
            f"\n[{index}] "
            f"{finding['type']}"
        )

        print(
            f"Severity: "
            f"{finding['severity']}"
        )

        print(
            f"Issue: "
            f"{finding['issue']}"
        )

        print(
        f"Priority: "
        f"{finding.get('priority', 'N/A')}"
    )

        print(
            f"Recommended Action: "
            f"{finding.get('recommended_action', 'N/A')}"
        )

    for key, value in finding.items():

        if key not in {
            "type",
            "severity",
            "issue",
            "priority",
            "recommended_action",
        }:

            print(
                f"{key}: {value}"
            )


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    findings = run_detection()

    print_findings(findings)