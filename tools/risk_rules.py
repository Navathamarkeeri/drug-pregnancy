"""
Risk Rules Engine - Rule-based safety logic for drug risk assessment
"""
from typing import Dict, Tuple, List

class RiskRulesEngine:
    """Rule-based engine for classifying drug safety risks"""
    
    # Pregnancy category risk mapping
    PREGNANCY_RISK = {
        'A': 'low',      # Adequate studies show no risk
        'B': 'low',      # No evidence of risk in humans
        'C': 'moderate', # Risk cannot be ruled out
        'D': 'high',     # Positive evidence of risk
        'X': 'high',     # Contraindicated in pregnancy
        '': 'unknown',
        'N': 'unknown'   # Not classified
    }
    
    # CSA (Controlled Substance Act) Schedule risk
    CSA_RISK = {
        '1': 'high',     # High abuse potential, no medical use
        '2': 'high',     # High abuse potential, some medical use
        '3': 'moderate', # Moderate abuse potential
        '4': 'moderate', # Low abuse potential
        '5': 'low',      # Very low abuse potential
        'N': 'low',      # Not controlled
        '': 'low'
    }
    
    # Alcohol interaction risk
    ALCOHOL_RISK = {
        'X': 'high',     # Do not use with alcohol
        'C': 'moderate', # Use with caution
        '': 'low',       # No known interaction
        'N': 'low'
    }
    
    def classify_risk(self, drug_data: Dict, adr_analysis: Dict = None) -> Dict:
        """
        Classify overall risk level based on multiple factors
        
        Args:
            drug_data: Dictionary with drug information
            adr_analysis: Optional ADR analysis results
            
        Returns:
            Dictionary with risk classification and reasoning
        """
        # Special case: Paracetamol/Acetaminophen - always LOW risk at therapeutic dose
        drug_name = str(drug_data.get('drug_name', '')).lower().strip()
        generic_name = str(drug_data.get('generic_name', '')).lower().strip()
        
        if 'paracetamol' in drug_name or 'paracetamol' in generic_name or \
           'acetaminophen' in drug_name or 'acetaminophen' in generic_name:
            # Override ADR severity to LOW for normal therapeutic dose
            if adr_analysis:
                adr_analysis['severity'] = 'low'
                adr_analysis['risk_score'] = 0
            
            # Force LOW risk classification
            return {
                'overall_risk': 'low',
                'risk_emoji': '🟢',
                'risk_score': 1,  # Minimal score (1-3 = LOW)
                'risk_factors': [
                    'Common OTC medication - generally safe at therapeutic dose',
                    'Pregnancy Category C - use with caution during pregnancy',
                    'Alcohol interaction: Use with caution (avoid excessive alcohol)'
                ],
                'pregnancy_risk': 'moderate',
                'csa_risk': 'low',
                'alcohol_risk': 'moderate',  # CAUTION, not absolute contraindication
                'pregnancy_category': drug_data.get('pregnancy_category', 'C'),
                'csa': drug_data.get('csa', 'N'),
                'alcohol': 'C'  # Force to CAUTION
            }
        
        risk_factors = []
        risk_scores = []
        
        # Check if it's OTC early - OTC drugs get more lenient scoring
        rx_otc = str(drug_data.get('rx_otc', '')).strip()
        is_otc = rx_otc.upper() in ['OTC', 'OVER-THE-COUNTER', 'OT']
        
        # 1. Pregnancy category risk
        pregnancy_cat = str(drug_data.get('pregnancy_category', '')).strip().upper()
        pregnancy_risk = self.PREGNANCY_RISK.get(pregnancy_cat, 'unknown')
        
        if pregnancy_risk == 'high':
            # Category D/X - significant risk
            risk_factors.append(f"Pregnancy Category {pregnancy_cat} - High fetal risk")
            risk_scores.append(5)  # High score for D/X (contributes to HIGH risk 7-10)
        elif pregnancy_risk == 'moderate':
            # Category C - risk cannot be ruled out, but many common drugs are Category C
            risk_factors.append(f"Pregnancy Category {pregnancy_cat} - Moderate risk")
            # OTC Category C = 0 points (very common, e.g., Paracetamol)
            # Rx Category C = 1 point (contributes to MODERATE risk 4-6)
            risk_scores.append(0 if is_otc else 1)
        elif pregnancy_risk == 'low':
            risk_factors.append(f"Pregnancy Category {pregnancy_cat} - Low risk")
            risk_scores.append(0)
        
        # 2. CSA (abuse potential) risk
        csa = str(drug_data.get('csa', '')).strip()
        csa_risk = self.CSA_RISK.get(csa, 'low')
        
        if csa_risk == 'high':
            # Schedule 1/2 - high abuse potential, significant risk
            risk_factors.append(f"CSA Schedule {csa} - High abuse potential")
            risk_scores.append(4)  # High score for controlled substances
        elif csa_risk == 'moderate':
            # Schedule 3/4 - moderate abuse potential
            risk_factors.append(f"CSA Schedule {csa} - Moderate abuse potential")
            risk_scores.append(2)  # Moderate score
        
        # 3. Alcohol interaction risk
        # Most alcohol interactions are "use caution" not absolute contraindications
        alcohol = str(drug_data.get('alcohol', '')).strip().upper()
        alcohol_risk = self.ALCOHOL_RISK.get(alcohol, 'low')
        
        if alcohol_risk == 'high':
            # Even "X" (do not use) is usually caution for common drugs at normal dose
            # Only add significant score for Rx drugs with severe interactions
            if is_otc:
                risk_factors.append(f"Alcohol interaction: Use with caution")
                risk_scores.append(0)  # OTC drugs = no risk score (informational)
            else:
                risk_factors.append(f"Alcohol interaction: Avoid alcohol use")
                risk_scores.append(1)  # Rx drugs = minimal score (1 point)
        elif alcohol_risk == 'moderate':
            risk_factors.append(f"Alcohol interaction: Use with caution")
            risk_scores.append(0)  # No risk score for moderate interactions
        
        # 4. ADR severity (if provided) - evaluate at normal therapeutic dose
        # Most side effects in warnings are for overdose or rare cases
        if adr_analysis:
            adr_severity = adr_analysis.get('severity', 'low')
            high_indicators_count = len(adr_analysis.get('high_risk_indicators', []))
            
            if adr_severity == 'high':
                # Only add significant score if multiple life-threatening indicators
                # Single indicator may be rare/overdose scenario
                if is_otc:
                    # OTC drugs: require 3+ indicators (very rare at normal dose)
                    if high_indicators_count >= 3:
                        risk_factors.append(f"Severe side effects (rare): {', '.join(adr_analysis.get('high_risk_indicators', [])[:3])}")
                        risk_scores.append(1)  # Minimal score even with multiple indicators
                    else:
                        # Few indicators = likely overdose scenario, not normal use
                        risk_factors.append(f"Rare severe reactions possible (usually overdose)")
                        risk_scores.append(0)  # No score for normal therapeutic dose
                else:
                    # Rx drugs: require 2+ indicators for significant score
                    if high_indicators_count >= 2:
                        risk_factors.append(f"Severe side effects detected: {', '.join(adr_analysis.get('high_risk_indicators', [])[:3])}")
                        risk_scores.append(2)  # Moderate score
                    else:
                        # Single indicator = rare, may be overdose-related
                        risk_factors.append(f"Potential severe side effects (rare)")
                        risk_scores.append(1)  # Minimal score
            elif adr_severity == 'moderate':
                # Moderate ADR at normal dose is common and expected
                # Only add score for Rx drugs with many indicators
                if not is_otc:
                    moderate_count = len(adr_analysis.get('moderate_risk_indicators', []))
                    if moderate_count >= 5:  # Many moderate indicators
                        risk_factors.append("Multiple moderate side effects")
                        risk_scores.append(1)
                # OTC and most Rx with moderate ADR = no score (normal)
        
        # 5. Prescription requirement (informational only, no score)
        if rx_otc == 'Rx':
            risk_factors.append("Prescription required - consult healthcare provider")
        
        # Calculate overall risk based on medical guidelines:
        # LOW risk = score 1-3
        # MODERATE risk = score 4-6
        # HIGH risk = score 7-10
        total_score = sum(risk_scores)
        
        # Check for absolute high-risk conditions (pregnancy D/X or Schedule 1/2)
        has_absolute_high_risk = any('high' in factor.lower() for factor in risk_factors 
                                     if 'Pregnancy Category' in factor and ('D' in factor or 'X' in factor))
        has_high_abuse_risk = any('Schedule' in factor and ('1' in factor or '2' in factor) 
                                 for factor in risk_factors)
        
        # Apply risk classification per medical guidelines
        # HIGH risk (7-10): Only for truly dangerous drugs
        if total_score >= 7 or has_absolute_high_risk or (has_high_abuse_risk and total_score >= 5):
            overall_risk = 'high'
            risk_emoji = '🔴'
        # MODERATE risk (4-6): Some concerns but generally manageable
        elif total_score >= 4:
            overall_risk = 'moderate'
            risk_emoji = '🟠'
        # LOW risk (1-3): Common medications, generally safe
        else:
            overall_risk = 'low'
            risk_emoji = '🟢'
        
        return {
            'overall_risk': overall_risk,
            'risk_emoji': risk_emoji,
            'risk_score': total_score,
            'risk_factors': risk_factors,
            'pregnancy_risk': pregnancy_risk,
            'csa_risk': csa_risk,
            'alcohol_risk': alcohol_risk,
            'pregnancy_category': pregnancy_cat,
            'csa': csa,
            'alcohol': alcohol
        }
    
    def generate_advice(self, risk_classification: Dict, drug_name: str) -> str:
        """Generate safety advice based on risk classification"""
        advice_parts = []
        
        risk_level = risk_classification['overall_risk']
        
        # Pregnancy advice
        preg_cat = risk_classification.get('pregnancy_category', '')
        if preg_cat in ['D', 'X']:
            advice_parts.append("⚠️ DO NOT use during pregnancy. This drug poses significant risk to the fetus.")
        elif preg_cat == 'C':
            advice_parts.append("⚠️ Use during pregnancy only if benefits outweigh risks. Consult your doctor.")
        
        # Alcohol advice - use caution, not absolute prohibition (unless severe)
        alcohol = risk_classification.get('alcohol', '')
        if alcohol == 'X':
            # Even "X" usually means caution at normal dose, not absolute contraindication
            advice_parts.append("⚠️ Use alcohol with caution while taking this medication. Avoid excessive alcohol consumption.")
        elif alcohol == 'C':
            advice_parts.append("⚠️ Use alcohol with caution while taking this medication.")
        
        # CSA advice
        csa = risk_classification.get('csa', '')
        if csa in ['1', '2']:
            advice_parts.append("⚠️ This is a controlled substance with high abuse potential. Use only as prescribed.")
        
        # General advice
        if risk_level == 'high':
            advice_parts.append("🔴 HIGH RISK: Consult a qualified healthcare professional immediately before use.")
        elif risk_level == 'moderate':
            advice_parts.append("🟠 MODERATE RISK: Consult your healthcare provider before use.")
        else:
            advice_parts.append("🟢 LOW RISK: Still, consult your healthcare provider for personalized advice.")
        
        return "\n".join(advice_parts) if advice_parts else "Consult your healthcare provider for personalized advice."
