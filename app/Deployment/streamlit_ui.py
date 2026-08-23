import sys
from pathlib import Path

import streamlit as st


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# APPLICATION IMPORTS
# ============================================================

from app.proactive.detector import run_detection
from app.agent.graph import chat


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="ParcelPilot AI Support",
    page_icon="📦",
    layout="wide",
)


# ============================================================
# MOCK AUTHENTICATION
# ============================================================

AUTHENTICATED_ACCOUNT_ID = "ACCT-001"


# ============================================================
# HEADER
# ============================================================

st.title("📦 ParcelPilot AI Support")

st.caption(
    "AI-powered customer support and operations intelligence."
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("🔐 Account")

    st.info(
        f"Authenticated Account\n\n"
        f"**{AUTHENTICATED_ACCOUNT_ID}**"
    )

    st.caption(
        "Authentication is mocked for demonstration. "
        "Account-level authorization is enforced in the "
        "backend data/tool layer."
    )

    st.divider()

    st.header("💡 Example Questions")

    st.markdown(
        """
        **Orders**

        • What is the status of ORD-1001?

        • Show me the details of ORD-1001.

        **Policies**

        • Can Northstar cancel ORD-1001 without a fee?

        **Tickets**

        • What is the status of TKT-501?

        **Escalation**

        • Prepare an urgent escalation for TKT-501.
        """
    )


# ============================================================
# TABS
# ============================================================

chat_tab, proactive_tab = st.tabs(
    [
        "💬 User Support Chat",
        "📊 Proactive Detection",
    ]
)


# ============================================================
# USER CHAT
# ============================================================

with chat_tab:

    st.subheader("💬 ParcelPilot AI Support")

    st.write(
        "Ask questions about your orders, account, "
        "support tickets, policies, or request an escalation."
    )

    # --------------------------------------------------------
    # CHAT HISTORY
    # --------------------------------------------------------

    if "messages" not in st.session_state:

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I'm the ParcelPilot AI Support "
                    "Agent. How can I help you today?"
                ),
            }
        ]


    # --------------------------------------------------------
    # DISPLAY CHAT HISTORY
    # --------------------------------------------------------

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])


    # --------------------------------------------------------
    # USER QUESTION
    # --------------------------------------------------------

    user_question = st.chat_input(
        "Ask about an order, ticket, account, or policy..."
    )


    # --------------------------------------------------------
    # PROCESS USER QUESTION
    # --------------------------------------------------------

    if user_question:

        # Show user message
        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_question,
            }
        )

        with st.chat_message("user"):
            st.markdown(user_question)


        # ----------------------------------------------------
        # CALL EXISTING AI AGENT
        # ----------------------------------------------------

        with st.chat_message("assistant"):

            with st.spinner(
                "ParcelPilot AI is processing your request..."
            ):

                try:

                    response = chat(
                        user_question,
                        AUTHENTICATED_ACCOUNT_ID,
                    )

                except Exception as e:

                    response = (
                        "Sorry, I encountered an error "
                        "while processing your request.\n\n"
                        f"Error: `{str(e)}`"
                    )

            st.markdown(response)


        # ----------------------------------------------------
        # SAVE AI RESPONSE
        # ----------------------------------------------------

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": response,
            }
        )


    # --------------------------------------------------------
    # CLEAR CHAT
    # --------------------------------------------------------

    if st.button(
        "🗑️ Clear Chat",
        key="clear_chat",
    ):

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I'm the ParcelPilot AI Support "
                    "Agent. How can I help you today?"
                ),
            }
        ]

        st.rerun()


# ============================================================
# PROACTIVE DETECTION
# ============================================================

with proactive_tab:

    st.header("📊 ParcelPilot Operations Intelligence")

    st.caption(
        "Proactive monitoring of support activity, "
        "operational anomalies, and SLA risks."
    )


    # --------------------------------------------------------
    # LOAD FINDINGS
    # --------------------------------------------------------

    try:

        findings = run_detection()

    except Exception as e:

        st.error(
            f"Unable to run proactive detection: {e}"
        )

        findings = []


    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    critical_count = sum(
        1
        for finding in findings
        if finding.get("severity") == "CRITICAL"
    )

    high_count = sum(
        1
        for finding in findings
        if finding.get("priority") == "HIGH"
    )

    review_count = sum(
        1
        for finding in findings
        if finding.get("type") == "SLA Review Required"
    )


    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "🔴 Critical",
            critical_count,
        )

    with col2:

        st.metric(
            "🟠 High Priority",
            high_count,
        )

    with col3:

        st.metric(
            "🟡 Review Required",
            review_count,
        )


    st.divider()


    # --------------------------------------------------------
    # FINDINGS
    # --------------------------------------------------------

    st.subheader("Detected Issues")


    if not findings:

        st.success(
            "No issues detected."
        )

    else:

        for index, finding in enumerate(
            findings,
            start=1,
        ):

            severity = finding.get(
                "severity",
                "UNKNOWN",
            )

            issue_type = finding.get(
                "type",
                "Unknown",
            )

            issue = finding.get(
                "issue",
                "Unknown issue",
            )

            priority = finding.get(
                "priority",
                "N/A",
            )

            action = finding.get(
                "recommended_action",
                "No recommendation available.",
            )


            with st.container(border=True):

                st.markdown(
                    f"### {index}. {issue}"
                )

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.write(
                        f"**Type:** {issue_type}"
                    )

                with col2:

                    st.write(
                        f"**Severity:** {severity}"
                    )

                with col3:

                    st.write(
                        f"**Priority:** {priority}"
                    )

                st.write(
                    f"**Recommended Action:** {action}"
                )


                # ------------------------------------------------
                # SUPPORTING EVIDENCE
                # ------------------------------------------------

                evidence = {
                    key: value
                    for key, value in finding.items()
                    if key not in {
                        "type",
                        "severity",
                        "issue",
                        "priority",
                        "recommended_action",
                    }
                }


                if evidence:

                    with st.expander(
                        "View evidence"
                    ):

                        for key, value in evidence.items():

                            st.write(
                                f"**{key}:** {value}"
                            )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "ParcelPilot AI Support & Operations Intelligence"
)
