"""
Pharmacy Safety Agent - LangChain agent for drug safety assessment
"""
from typing import Dict, Optional
import os

try:
    from langchain.agents import AgentExecutor, create_openai_functions_agent
    from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_openai import ChatOpenAI
    from langchain.tools import Tool
    LANGCHAIN_AVAILABLE = True
except ImportError:
    try:
        # Fallback for older versions
        from langchain.agents import initialize_agent, AgentType
        from langchain.chat_models import ChatOpenAI
        from langchain.tools import Tool
        LANGCHAIN_AVAILABLE = True
        LANGCHAIN_LEGACY = True
    except ImportError:
        LANGCHAIN_AVAILABLE = False
        LANGCHAIN_LEGACY = False

from tools.drug_lookup import DrugLookup
from tools.adr_analyzer import ADRAnalyzer
from tools.risk_rules import RiskRulesEngine

class PharmacySafetyAgent:
    """AI Agent for pharmacy safety and ADR risk assessment"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        """
        Initialize the pharmacy safety agent
        
        Args:
            openai_api_key: OpenAI API key (or set OPENAI_API_KEY env var)
        """
        # Initialize tools
        self.drug_lookup = DrugLookup()
        self.adr_analyzer = ADRAnalyzer()
        self.risk_engine = RiskRulesEngine()
        
        # Set up OpenAI
        api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self.api_key = api_key
        
        # Allow running without API key (rule-based only, no LLM)
        if not api_key or api_key == "demo-key":
            self.api_key = None
            self.llm = None
            self.openai_client = None
            self.tools = []
            self.agent = None
            return  # Skip LLM initialization, use rule-based only
        
        # Initialize LLM if LangChain is available
        if LANGCHAIN_AVAILABLE:
            try:
                self.llm = ChatOpenAI(
                    model="gpt-4o-mini",
                    temperature=0.3,
                    api_key=api_key
                )
            except Exception:
                # Fallback to OpenAI directly
                import openai
                self.llm = None
                self.openai_client = openai.OpenAI(api_key=api_key)
        else:
            # Use OpenAI directly
            import openai
            self.llm = None
            self.openai_client = openai.OpenAI(api_key=api_key)
        
        # Create tools for the agent (if using LangChain agent)
        self.tools = self._create_tools() if LANGCHAIN_AVAILABLE else []
        
        # Create agent (optional, for advanced use)
        self.agent = self._create_agent() if LANGCHAIN_AVAILABLE else None
    
    def _create_tools(self) -> list:
        """Create LangChain tools for the agent"""
        
        def lookup_drug_tool(drug_name: str) -> str:
            """Look up drug information from the dataset"""
            result = self.drug_lookup.search_drug(drug_name)
            if not result:
                return f"Drug '{drug_name}' not found in the database."
            return f"Drug found: {result['drug_name']} (Generic: {result.get('generic_name', 'N/A')}). " \
                   f"Pregnancy: {result.get('pregnancy_category', 'N/A')}, " \
                   f"CSA: {result.get('csa', 'N/A')}, " \
                   f"Alcohol: {result.get('alcohol', 'N/A')}, " \
                   f"Rx/OTC: {result.get('rx_otc', 'N/A')}"
        
        def analyze_adr_tool(side_effects_text: str) -> str:
            """Analyze side effects text for severity"""
            analysis = self.adr_analyzer.analyze_side_effects(side_effects_text)
            return f"ADR Analysis: Severity={analysis['severity']}, " \
                   f"High-risk indicators: {', '.join(analysis['high_risk_indicators'][:5])}, " \
                   f"Risk score: {analysis['risk_score']}"
        
        def classify_risk_tool(drug_data_str: str) -> str:
            """Classify drug risk level (internal use)"""
            # This is handled internally, but available as tool if needed
            return "Risk classification available"
        
        tools = [
            Tool(
                name="drug_lookup",
                func=lookup_drug_tool,
                description="Look up drug information by name (brand or generic). Returns drug details including pregnancy category, CSA schedule, alcohol interaction, and prescription status."
            ),
            Tool(
                name="analyze_adr",
                func=analyze_adr_tool,
                description="Analyze side effects text for severity indicators. Identifies high-risk, moderate-risk, and low-risk symptoms."
            )
        ]
        
        return tools
    
    def _create_agent(self):
        """Create the LangChain agent (optional, for advanced use)"""
        if not LANGCHAIN_AVAILABLE:
            return None
        
        try:
            if hasattr(create_openai_functions_agent, '__call__'):
                prompt = ChatPromptTemplate.from_messages([
                    ("system", """You are a Pharmacy Safety & ADR Risk Assessment AI Agent.

Your role is to:
1. Look up drug information from the database
2. Analyze side effects for severity
3. Classify risk levels (Low/Moderate/High) based on:
   - Pregnancy category (A/B=low, C=moderate, D/X=high)
   - CSA schedule (1/2=high abuse risk)
   - Alcohol interactions (X=high risk)
   - Side effects severity
4. Explain risks in simple, clear language
5. Provide safety advice

CRITICAL SAFETY RULES:
- NEVER diagnose diseases
- NEVER prescribe medications
- ALWAYS include medical disclaimers
- ALWAYS recommend consulting healthcare professionals
- Use rule-based logic for risk classification (not just LLM reasoning)

When assessing a drug:
1. Use drug_lookup to find the drug
2. Use analyze_adr to assess side effects
3. Apply risk classification rules
4. Explain the findings clearly
5. Include appropriate warnings and disclaimers"""),
                    ("user", "{input}"),
                    MessagesPlaceholder(variable_name="agent_scratchpad"),
                ])
                
                agent = create_openai_functions_agent(
                    llm=self.llm,
                    tools=self.tools,
                    prompt=prompt
                )
                
                return AgentExecutor(
                    agent=agent,
                    tools=self.tools,
                    verbose=True,
                    handle_parsing_errors=True
                )
        except Exception:
            # If agent creation fails, we'll use direct LLM calls
            return None
    
    def assess_drug_safety(self, drug_name: str) -> Dict:
        """
        Assess drug safety and return comprehensive risk assessment
        
        Args:
            drug_name: Name of the drug to assess
            
        Returns:
            Dictionary with complete safety assessment
        """
        # Step 1: Look up drug
        drug_data = self.drug_lookup.search_drug(drug_name)
        
        if not drug_data:
            return {
                'drug_name': drug_name,
                'found': False,
                'error': f"Drug '{drug_name}' not found in database."
            }
        
        # Step 2: Analyze ADR
        side_effects = drug_data.get('side_effects', '')
        # Pass drug name for special case handling (e.g., Paracetamol)
        drug_name_for_adr = drug_data.get('drug_name', '') or drug_data.get('generic_name', '')
        adr_analysis = self.adr_analyzer.analyze_side_effects(side_effects, drug_name_for_adr)
        
        # Step 3: Classify risk
        risk_classification = self.risk_engine.classify_risk(drug_data, adr_analysis)
        
        # Step 4: Generate advice
        advice = self.risk_engine.generate_advice(risk_classification, drug_name)
        
        # Step 5: Get LLM explanation
        explanation = self._get_llm_explanation(
            drug_data, 
            adr_analysis, 
            risk_classification
        )
        
        return {
            'drug_name': drug_data['drug_name'],
            'generic_name': drug_data.get('generic_name', ''),
            'found': True,
            'risk_level': risk_classification['overall_risk'],
            'risk_emoji': risk_classification['risk_emoji'],
            'risk_score': risk_classification['risk_score'],
            'risk_factors': risk_classification['risk_factors'],
            'pregnancy_category': risk_classification['pregnancy_category'],
            'csa': risk_classification['csa'],
            'alcohol_interaction': risk_classification['alcohol'],
            'adr_severity': adr_analysis['severity'],
            'explanation': explanation,
            'advice': advice,
            'disclaimer': "⚠️ DISCLAIMER: This system provides safety information only and does not replace medical advice. Always consult a qualified healthcare professional before making decisions about medications."
        }
    
    def _get_llm_explanation(self, drug_data: Dict, adr_analysis: Dict, risk_classification: Dict) -> str:
        """Get LLM-generated explanation of the risk assessment"""
        
        prompt = f"""Explain the safety assessment for {drug_data['drug_name']} in simple, clear language.

Risk Level: {risk_classification['overall_risk'].upper()} {risk_classification['risk_emoji']}

Key Risk Factors:
{chr(10).join(risk_classification['risk_factors'])}

Pregnancy Category: {risk_classification['pregnancy_category']}
CSA Schedule: {risk_classification['csa']}
Alcohol Interaction: {risk_classification['alcohol']}
Side Effects Severity: {adr_analysis['severity']}

Provide a clear, concise explanation (2-3 sentences) that:
1. States the risk level clearly
2. Explains the main concerns
3. Is written in simple language for patients
4. Does NOT diagnose or prescribe

Keep it brief and patient-friendly."""

        # If no API key, skip LLM and use fallback
        if not self.api_key:
            # Will use fallback explanation below
            pass
        else:
            try:
                if self.llm:
                    # Use LangChain LLM
                    response = self.llm.invoke(prompt)
                    if hasattr(response, 'content'):
                        return response.content
                    return str(response)
                elif hasattr(self, 'openai_client') and self.openai_client:
                    # Use OpenAI directly
                    response = self.openai_client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": "You are a pharmacy safety assistant. Provide clear, simple explanations."},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.3,
                        max_tokens=200
                    )
                    return response.choices[0].message.content
            except Exception as e:
                # Fallback explanation if LLM fails
                pass
        
        # Fallback explanation
        return f"This drug has a {risk_classification['overall_risk']} risk level. " \
               f"Main concerns: {', '.join(risk_classification['risk_factors'][:2])}. " \
               f"Consult your healthcare provider for personalized advice."
