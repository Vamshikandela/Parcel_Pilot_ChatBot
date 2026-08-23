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

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="ParcelPilot Operations Intelligence",
    page_icon="📊",
    layout="wide",
)


# ============================================================
# HEADER
# ============================================================

st.title("📊 ParcelPilot Operations Intelligence")

st.caption(
    "Proactive monitoring of support activity, operational anomalies, "
    "and SLA risks."
)


# ============================================================
# LOAD FINDINGS
# ============================================================

findings = run_detection()


# ============================================================
# SUMMARY
# ============================================================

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


# ============================================================
# FINDINGS
# ============================================================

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

            # Show supporting evidence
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