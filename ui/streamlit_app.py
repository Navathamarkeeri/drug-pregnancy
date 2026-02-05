"""
Streamlit UI for Pharmacy Safety Agent
Run from project root: streamlit run ui/streamlit_app.py
"""

import os
import sys

# Ensure project root is on path and CWD (fixes local + Streamlit Cloud)
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_THIS_DIR)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)
os.chdir(_PROJECT_ROOT)

import streamlit as st

# Lazy import after path is set so agent/tools resolve
def _load_agent():
    from agent.pharmacy_agent import PharmacySafetyAgent
    return PharmacySafetyAgent

# Page configuration
st.set_page_config(
    page_title="Drug Safety Analyzer",
    page_icon="💊",
    layout="centered"
)

# Session state initialization
if "agent" not in st.session_state:
    st.session_state.agent = None


def initialize_agent(api_key: str | None):
    """Initialize pharmacy safety agent. Uses env/sidebar key for LLM; works without key (rule-based only)."""
    if st.session_state.agent is None:
        key = (api_key or "").strip() or None
        try:
            with st.spinner("Initializing agent..."):
                PharmacySafetyAgent = _load_agent()
                st.session_state.agent = PharmacySafetyAgent(openai_api_key=key)
            return st.session_state.agent
        except Exception as e:
            st.error(f"Initialization error: {e}")
            return None
    return st.session_state.agent


# --- Sidebar: API key only when not set by deployer (so visitors can just search) ---
st.sidebar.header("⚙️ Configuration")
env_key = os.getenv("OPENAI_API_KEY", "").strip()
if env_key:
    # Deployed app: owner set OPENAI_API_KEY in Streamlit secrets → visitors just search, no input
    st.sidebar.success("Ready. Enter a drug name below and click **Analyze**.")
    api_key = env_key
else:
    # No secret: optional key for AI explanations; app works without it (rule-based)
    api_key = st.sidebar.text_input(
        "OpenAI API Key (optional)",
        type="password",
        key="openai_api_key",
        help="Add a key for AI explanations. Leave empty to use rule-based assessment only.",
    )
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
    else:
        st.sidebar.caption("No key? You can still search — results use rule-based assessment.")

# Initialize agent (with key = LLM explanations; without = rule-based only)
agent = initialize_agent(api_key or None)

# Main UI
st.title("💊 Pharmacy Safety & ADR Risk Assessment")
st.caption(
    "AI agent evaluating drug safety, side effects, pregnancy risk, "
    "alcohol interaction, and abuse potential."
)

st.markdown("---")

# Drug input (stable key avoids element_id errors)
drug_name = st.text_input(
    "Enter Drug Name",
    placeholder="Example: Paracetamol, Ibuprofen, Isotretinoin",
    key="drug_name_input",
)
analyze = st.button("🔍 Analyze Drug Safety", use_container_width=True, key="analyze_btn")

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
