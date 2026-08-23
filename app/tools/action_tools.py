from pathlib import Path
import json
from datetime import datetime

from langchain_core.tools import tool


PROJECT_ROOT = Path(__file__).resolve().parents[2]

ESCALATION_FILE = (
    PROJECT_ROOT / "data" / "escalations.json"
)


def _load_escalations():
    """Load existing escalations."""

    if not ESCALATION_FILE.exists():
        return []

    with open(
        ESCALATION_FILE,
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def _save_escalations(escalations):
    """Save escalations."""

    ESCALATION_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        ESCALATION_FILE,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            escalations,
            file,
            indent=2,
        )


@tool
def prepare_escalation(
    account_id: str,
    reason: str,
    priority: str = "normal",
) -> str:
    """
    Prepare an escalation for user confirmation.

    This tool DOES NOT create the escalation.
    It only prepares the proposed action.
    """

    if priority not in {
        "low",
        "normal",
        "high",
        "urgent",
    }:
        return (
            "Invalid priority. "
            "Use low, normal, high, or urgent."
        )

    return (
        "ESCALATION PREVIEW\n"
        f"Account: {account_id}\n"
        f"Priority: {priority}\n"
        f"Reason: {reason}\n\n"
        "No escalation has been created yet.\n"
        "Explicit user confirmation is required."
    )


@tool
def create_escalation(
    account_id: str,
    reason: str,
    priority: str = "normal",
) -> str:
    """
    Create an escalation AFTER explicit user confirmation.
    """

    if priority not in {
        "low",
        "normal",
        "high",
        "urgent",
    }:
        return (
            "Invalid priority. "
            "Use low, normal, high, or urgent."
        )

    escalations = _load_escalations()

    escalation_id = (
        f"ESC-{len(escalations) + 1:04d}"
    )

    escalation = {
        "escalation_id": escalation_id,
        "account_id": account_id,
        "reason": reason,
        "priority": priority,
        "created_at": datetime.now().isoformat(),
        "status": "open",
    }

    escalations.append(escalation)

    _save_escalations(escalations)

    return (
        f"Escalation {escalation_id} created successfully."
    )