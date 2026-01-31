"""
Streamlit UI for Pharmacy Safety Agent
Improved Layout Version
"""

import streamlit as st
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.pharmacy_agent import PharmacySafetyAgent

# Page configuration
st.set_page_config(
    page_title="Drug Safety Analyzer",
    page_icon="💊",
    layout="centered"
)

# Session state initialization
if "agent" not in st.session_state:
    st.session_state.agent = None


def initialize_agent():
    """Initialize pharmacy safety agent"""
    if st.session_state.agent is None:
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            api_key = st.sidebar.text_input(
                "OpenAI API Key",
                type="password"
            )

            if not api_key:
                st.warning("Enter API key in sidebar to continue.")
                return None

        try:
            with st.spinner("Initializing agent..."):
                st.session_state.agent = PharmacySafetyAgent(
                    openai_api_key=api_key
                )
            return st.session_state.agent

        except Exception as e:
            st.error(f"Initialization error: {e}")
            return None

    return st.session_state.agent


# Sidebar configuration
st.sidebar.header("⚙️ Configuration")

api_key = st.sidebar.text_input(
    "OpenAI API Key",
    value=os.getenv("OPENAI_API_KEY", ""),
    type="password"
)

if api_key:
    os.environ["OPENAI_API_KEY"] = api_key

# Initialize agent
agent = initialize_agent()

# Main UI
st.title("💊 Pharmacy Safety & ADR Risk Assessment")
st.caption(
    "AI agent evaluating drug safety, side effects, pregnancy risk, "
    "alcohol interaction, and abuse potential."
)

st.markdown("---")

# Drug input
drug_name = st.text_input(
    "Enter Drug Name",
    placeholder="Example: Paracetamol, Ibuprofen, Isotretinoin"
)

analyze = st.button("🔍 Analyze Drug Safety", use_container_width=True)

# Run assessment
if analyze:
    if not drug_name:
        st.warning("Please enter a drug name.")
    elif not agent:
        st.error("Agent not initialized. Check API key.")
    else:
        with st.spinner("Assessing drug safety..."):
            try:
                result = agent.assess_drug_safety(drug_name)

                if not result.get("found", False):
                    st.error(f"Drug '{drug_name}' not found.")
                else:

                    # ---------------- Risk Display ----------------
                    risk_level = result.get("risk_level", "unknown")
                    risk_score = result.get("risk_score", 0)

                    if risk_level.lower() == "high":
                        st.error(f"🔴 HIGH RISK | Score: {risk_score}")
                    elif risk_level.lower() == "moderate":
                        st.warning(f"🟠 MODERATE RISK | Score: {risk_score}")
                    else:
                        st.success(f"🟢 LOW RISK | Score: {risk_score}")

                    # ---------------- Explanation ----------------
                    st.subheader("📝 Assessment Explanation")
                    st.info(result.get("explanation", "No explanation available"))

                    # ---------------- Risk Factors ----------------
                    risk_factors = result.get("risk_factors", [])
                    if risk_factors:
                        st.subheader("⚠️ Risk Factors")
                        for factor in risk_factors:
                            st.write(f"• {factor}")

                    # ---------------- Advice ----------------
                    st.subheader("💡 Safety Advice")
                    st.warning(result.get("advice", "No advice available"))

                    # ---------------- Drug Info ----------------
                    st.subheader("📋 Drug Information")

                    st.write(
                        f"**Drug Name:** {result.get('drug_name', 'N/A')}"
                    )
                    st.write(
                        f"**Generic Name:** {result.get('generic_name', 'N/A')}"
                    )
                    st.write(
                        f"**Pregnancy Category:** {result.get('pregnancy_category', 'N/A')}"
                    )
                    st.write(
                        f"**Controlled Substance Schedule:** {result.get('csa', 'N/A')}"
                    )
                    st.write(
                        f"**Alcohol Interaction:** {result.get('alcohol_interaction', 'N/A')}"
                    )
                    st.write(
                        f"**ADR Severity:** {result.get('adr_severity', 'N/A')}"
                    )

                    # ---------------- Disclaimer ----------------
                    st.subheader("⚠️ Disclaimer")
                    st.error(result.get("disclaimer", ""))

            except Exception as e:
                st.error(f"Error assessing drug: {str(e)}")

# Footer
st.markdown("---")
st.caption(
    "This system provides drug safety information only and does not "
    "replace professional medical advice."
)
