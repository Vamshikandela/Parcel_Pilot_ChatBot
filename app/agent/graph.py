import os
import json


from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from app.tools.data_tools import (
    lookup_order,
    lookup_account,
    lookup_ticket,
)

from app.trust.resolver import (
    parse_document_evidence,
    resolve_conflict,
)   

from app.tools.document_tool import document_search
from app.tools.action_tools import (
    prepare_escalation,
    create_escalation,
)
from langchain_core.messages import ToolMessage


load_dotenv()
AUTHENTICATED_ACCOUNT_ID = "ACCT-001"

# ============================================================
# MODEL
# ============================================================

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash",
    temperature=0,
    api_key=os.getenv("GEMINI_API_KEY"),
)


# ============================================================
# TOOLS
# ============================================================

TOOLS = {
    "lookup_order": lookup_order,
    "lookup_account": lookup_account,
    "lookup_ticket": lookup_ticket,
    "document_search": document_search,
    "prepare_escalation": prepare_escalation,
}


# ============================================================
# SYSTEM PROMPT
# ============================================================

SYSTEM_PROMPT = """
You are ParcelPilot AI Support Agent.

Use ONLY the supplied ParcelPilot data.

SOURCE PRIORITY:

1. Customer-specific agreement
2. Current Support Policy
3. Current SOP / Product Documentation
4. Historical tickets

Deprecated policies must NOT be treated as current.

Historical ticket resolutions are context only and may be
incorrect.

For questions involving an order:

1. Look up the order.
2. Identify the account_id.
3. Look up the account.
4. Search the applicable agreement.
5. Search current policy/SOP when needed.
6. Give a reasoned answer.

Never invent information.

Never expose information belonging to another account.

For state-changing actions:

NEVER execute an action automatically.

First prepare the action and ask the user for confirmation.

Only after explicit confirmation should the action be executed.

Be concise and explain the source/rule behind your answer.
"""


# ============================================================
# TOOL DEFINITIONS
# ============================================================

tool_schemas = [
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": (
                "Look up an order by order ID. "
                "Use for shipment status, cancellation, "
                "pickup, fees and carrier fault."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string"
                    }
                },
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_account",
            "description": (
                "Look up a ParcelPilot customer account."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "account_id": {
                        "type": "string"
                    }
                },
                "required": ["account_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_ticket",
            "description": (
                "Look up a ParcelPilot support ticket."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {
                        "type": "string"
                    }
                },
                "required": ["ticket_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "document_search",
            "description": (
                "Search ParcelPilot policies, SOPs, "
                "product documentation and customer agreements."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string"
                    },
                    "account_id": {
                        "type": ["string", "null"]
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "prepare_escalation",
            "description": (
                "Prepare an escalation preview. "
                "This does NOT create the escalation."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "account_id": {
                        "type": "string"
                    },
                    "reason": {
                        "type": "string"
                    },
                    "priority": {
                        "type": "string",
                        "enum": [
                            "low",
                            "normal",
                            "high",
                            "urgent",
                        ],
                    },
                },
                "required": [
                    "account_id",
                    "reason",
                ],
            },
        },
    },
]


# ============================================================
# TOOL EXECUTION
# ============================================================

def execute_tool(
    tool_name,
    arguments,
    authenticated_account_id,
):

    if tool_name not in TOOLS:
        return f"Unknown tool: {tool_name}"

    tool = TOOLS[tool_name]

    try:

        # ====================================================
        # SERVER-SIDE ACCESS CONTROL
        # ====================================================

        if tool_name in {
            "lookup_order",
            "lookup_account",
            "lookup_ticket",
            "document_search",
        }:

            arguments = {
                **arguments,
                "authenticated_account_id":
                    authenticated_account_id,
            }

        return tool.invoke(arguments)

    except Exception as e:

        return f"Tool execution error: {str(e)}"


# ============================================================
# CONFIRMATION
# ============================================================

def confirm_escalation(
    account_id,
    reason,
    priority,
    confirmation,
):
    """
    Execute escalation only after explicit confirmation.
    """

    confirmation = confirmation.strip().lower()

    if confirmation != "yes":

        return (
            "Escalation was NOT created. "
            "Explicit confirmation 'yes' is required."
        )

    return create_escalation.invoke(
        {
            "account_id": account_id,
            "reason": reason,
            "priority": priority,
        }
    )
# ============================================================
# PENDING ESCALATION STATE
# ============================================================

PENDING_ESCALATION = None





def get_text(content):
    """Convert Gemini content (string or list of blocks) to plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(block.get("text", ""))
            elif isinstance(block, str):
                parts.append(block)
        return "".join(parts)
    return str(content)
# ============================================================
# CHAT
# ============================================================

def chat(
    user_message,
    authenticated_account_id,
):

    global PENDING_ESCALATION

    # ========================================================
    # HANDLE EXISTING ESCALATION CONFIRMATION
    # ========================================================

    confirmation = user_message.strip().upper()

    if PENDING_ESCALATION is not None:

        if confirmation == "YES":

            escalation = PENDING_ESCALATION

            result = confirm_escalation(
                escalation["account_id"],
                escalation["reason"],
                escalation["priority"],
                "yes",
            )

            PENDING_ESCALATION = None

            return result

        if confirmation == "NO":

            PENDING_ESCALATION = None

            return (
                "Escalation cancelled. "
                "No escalation was created."
            )

        return (
            "A pending escalation requires explicit "
            "confirmation. Reply YES to create it "
            "or NO to cancel."
        )

    # ========================================================
    # HANDLE NEW ESCALATION REQUEST
    # ========================================================

    if "escalation" in user_message.lower():

        import re

        match = re.search(
            r"TKT-\d+",
            user_message.upper(),
        )

        if not match:

            return (
                "Please provide a valid ticket ID "
                "for the escalation."
            )

        ticket_id = match.group(0)

        ticket_result = execute_tool(
            "lookup_ticket",
            {
                "ticket_id": ticket_id,
            },
            authenticated_account_id,
        )

        if str(ticket_result).startswith(
            "Access denied"
        ):

            return str(ticket_result)

        reason = f"SLA breach for {ticket_id}"

        PENDING_ESCALATION = {
            "account_id": authenticated_account_id,
            "reason": reason,
            "priority": "urgent",
        }

        preview = prepare_escalation.invoke(
            {
                "account_id": authenticated_account_id,
                "reason": reason,
                "priority": "urgent",
            }
        )

        return (
            str(preview)
            + "\n\n"
            + "CONFIRMATION REQUIRED\n"
            + "Reply YES to create this escalation "
            + "or NO to cancel."
        )

    # ========================================================
    # NORMAL LLM CHAT
    # ========================================================

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": user_message,
        },
    ]

    document_evidence = []

    max_steps = 8

    for step in range(max_steps):

        
        # ----------------------------------------------------
        # MODEL CALL
        # ----------------------------------------------------

        response = llm.invoke(
            messages,
            tools=tool_schemas,
        )

        # ----------------------------------------------------
        # FINAL ANSWER
        # ----------------------------------------------------

        if not response.tool_calls:

            if document_evidence:

                trust_result = resolve_conflict(
                    document_evidence
                )

                print("\n[Trust Decision]")

                print(
                    "Status:",
                    trust_result["status"]
                )

                print(
                    "Confidence:",
                    trust_result["confidence"]
                )

                print(
                    "Reason:",
                    trust_result["reason"]
                )

                if (
                    trust_result["status"]
                    == "HUMAN_REVIEW"
                ):

                    return (
                        "I don't have enough reliable "
                        "evidence to answer this safely. "
                        "Human review is required."
                    )

            return get_text(response.content)

        # ----------------------------------------------------
        # ASSISTANT TOOL-CALL MESSAGE
        # ----------------------------------------------------

        messages.append(response)

        # ----------------------------------------------------
        # EXECUTE TOOLS
        # ----------------------------------------------------

        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            arguments = tool_call["args"]
            tool_call_id = tool_call["id"]

            result = execute_tool(
                tool_name,
                arguments,
                authenticated_account_id,
            )

            # ------------------------------------------------
            # TERMINAL SECURITY RESULTS
            # ------------------------------------------------

            if isinstance(result, str):

                if result.startswith(
                    "Access denied"
                ):

                    return result

                if result.startswith(
                    "No order found"
                ):

                    return result

                if result.startswith(
                    "No account found"
                ):

                    return result

                if result.startswith(
                    "No ticket found"
                ):

                    return result

            # ------------------------------------------------
            # DOCUMENT EVIDENCE
            # ------------------------------------------------

            if tool_name == "document_search":

                parsed_evidence = (
                    parse_document_evidence(
                        result
                    )
                )

                if parsed_evidence:

                    document_evidence.extend(
                        parsed_evidence
                    )

            # ------------------------------------------------
            # ESCALATION PREVIEW
            # ------------------------------------------------

            if tool_name == "prepare_escalation":

                PENDING_ESCALATION = {
                    "account_id":
                        arguments["account_id"],

                    "reason":
                        arguments["reason"],

                    "priority":
                        arguments.get(
                            "priority",
                            "normal",
                        ),
                }

            # ------------------------------------------------
            # TOOL RESULT
            # ------------------------------------------------

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call_id,
                )
            )

    return (
        "I could not complete the request within "
        "the allowed reasoning steps."
    )

if __name__ == "__main__":

    question = (
       "Prepare an urgent escalation for ACCT-001 because TKT-501 has breached its SLA."
    )

    print("\n========== USER ==========")
    print(question)

    print("\n========== AI ==========")

    answer = chat(
        question,
        "ACCT-001",
    )

    print(answer)

    # Ask for confirmation ONLY when an escalation
    # is actually pending.
    if PENDING_ESCALATION is not None:

        confirmation = input(
            "\nConfirm escalation? (YES/NO): "
        )

        result = chat(
            confirmation,
            "ACCT-001",
        )

        print(
            "\n========== CONFIRMATION RESULT =========="
        )

        print(result)
