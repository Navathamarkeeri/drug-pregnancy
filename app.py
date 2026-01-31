"""
Main entry point for Pharmacy Safety Agent
Can run as CLI, API, or UI
"""
import argparse
import os
import sys
from agent.pharmacy_agent import PharmacySafetyAgent

def run_cli(drug_name: str):
    """Run the agent from command line"""
    import io
    # Set UTF-8 encoding for Windows
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    print(f"\nAssessing drug safety for: {drug_name}\n")
    print("=" * 60)
    
    try:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("[INFO] OPENAI_API_KEY not set - using rule-based classification only")
            print("      (LLM explanations will be simplified)\n")
            # Create a dummy key to allow initialization, but it will use fallback
            api_key = "demo-key"
        
        try:
            agent = PharmacySafetyAgent(openai_api_key=api_key)
        except ValueError as e:
            if "demo-key" in str(api_key):
                # If demo key fails, create agent without LLM
                print("[INFO] Running in demo mode without LLM...\n")
                # We'll need to modify the agent to work without API key
                # For now, let's just show it needs the key but continue
                agent = PharmacySafetyAgent(openai_api_key=None)
            else:
                raise
        result = agent.assess_drug_safety(drug_name)
        
        if not result.get('found', False):
            print(f"❌ Drug '{drug_name}' not found in database.")
            return
        
        # Display results
        print(f"\nDrug: {result['drug_name']}")
        if result.get('generic_name'):
            print(f"   Generic: {result['generic_name']}")
        
        risk_emoji = result.get('risk_emoji', '?')
        risk_level = result.get('risk_level', 'unknown').upper()
        print(f"\n[{risk_emoji}] Risk Level: {risk_level}")
        print(f"   Risk Score: {result.get('risk_score', 0)}")
        
        print(f"\nDetails:")
        print(f"   Pregnancy Category: {result.get('pregnancy_category', 'N/A')}")
        print(f"   CSA Schedule: {result.get('csa', 'N/A')}")
        print(f"   Alcohol Interaction: {result.get('alcohol_interaction', 'N/A')}")
        print(f"   ADR Severity: {result.get('adr_severity', 'N/A')}")
        
        risk_factors = result.get('risk_factors', [])
        if risk_factors:
            print(f"\nRisk Factors:")
            for factor in risk_factors:
                print(f"   - {factor}")
        
        print(f"\nExplanation:")
        print(f"   {result.get('explanation', 'N/A')}")
        
        print(f"\nAdvice:")
        advice = result.get('advice', 'N/A')
        for line in advice.split('\n'):
            if line.strip():
                print(f"   {line}")
        
        print(f"\n{result.get('disclaimer', '')}")
        print("=" * 60)
        
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()

def run_api(host: str = "0.0.0.0", port: int = 8000):
    """Run the FastAPI server"""
    import uvicorn
    from api.endpoints import app
    print(f"\n🚀 Starting API server on http://{host}:{port}")
    print("📚 API docs available at http://localhost:8000/docs\n")
    uvicorn.run(app, host=host, port=port)

def run_ui():
    """Run the Streamlit UI"""
    import subprocess
    streamlit_path = os.path.join(os.path.dirname(__file__), "ui", "streamlit_app.py")
    print(f"\n🚀 Starting Streamlit UI...\n")
    subprocess.run([sys.executable, "-m", "streamlit", "run", streamlit_path])

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Pharmacy Safety & ADR Risk Assessment Agent"
    )
    parser.add_argument(
        "mode",
        choices=["cli", "api", "ui"],
        help="Run mode: cli (command line), api (FastAPI server), ui (Streamlit UI)"
    )
    parser.add_argument(
        "--drug",
        type=str,
        help="Drug name (for CLI mode)"
    )
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="API host (for API mode)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="API port (for API mode)"
    )
    
    args = parser.parse_args()
    
    if args.mode == "cli":
        if not args.drug:
            print("❌ Error: --drug argument required for CLI mode")
            print("Usage: python app.py cli --drug 'Isotretinoin'")
            return
        run_cli(args.drug)
    elif args.mode == "api":
        run_api(args.host, args.port)
    elif args.mode == "ui":
        run_ui()

if __name__ == "__main__":
    main()
