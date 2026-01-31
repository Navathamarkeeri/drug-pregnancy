"""
ADR Analyzer - NLP analysis of side effects text
"""
import re
import pandas as pd
from typing import Dict, List, Tuple

class ADRAnalyzer:
    """Analyzes Adverse Drug Reaction (ADR) text for severity indicators"""
    
    # High severity keywords (only truly life-threatening or severe conditions)
    HIGH_SEVERITY_KEYWORDS = [
        'anaphylaxis', 'anaphylactic shock', 'difficult breathing', 'breathing difficulty',
        'swelling in your face', 'swelling in your throat', 'throat swelling',
        'severe skin reaction', 'severe drug reaction', 'stevens-johnson syndrome',
        'toxic epidermal necrolysis', 'severe allergic reaction',
        'irregular heart rhythm', 'cardiac arrest', 'heart attack',
        'little or no urination', 'kidney failure', 'acute kidney injury',
        'yellowing of your skin', 'yellowing of your eyes', 'jaundice', 'liver failure',
        'acute liver failure', 'pancreas problems', 'pancreatitis',
        'life-threatening', 'seek emergency medical', 'call your doctor at once',
        'go to emergency', 'emergency room'
    ]
    
    # Moderate severity keywords (require medical attention but not immediately life-threatening)
    # Removed generic terms that appear in standard warnings for common drugs
    MODERATE_SEVERITY_KEYWORDS = [
            'persistent vomiting', 'persistent diarrhea', 'persistent fever',
            'worsening symptoms', 'unusual bleeding', 'abnormal bleeding',
            'high potassium', 'electrolyte imbalances', 'confusion', 'slurred speech',
            'severe muscle pain', 'severe joint pain', 'high fever', 'severe chills',
            'swollen glands', 'easy bruising', 'excessive bleeding', 'dark urine',
            'severe loss of appetite', 'severe upper stomach pain', 'severe nausea',
            'chest pain', 'short of breath', 'severe weakness', 'severe rash',
            'severe headaches', 'severe stomach pain'
            # Removed 'liver problems' and 'kidney problems' - too generic, appear in standard warnings
        ]
    
    # Low severity keywords (mild symptoms)
    LOW_SEVERITY_KEYWORDS = [
        'mild', 'slight', 'minor', 'common side effects', 'may include',
        'upset stomach', 'mild diarrhea', 'mild headache', 'dizziness',
        'dryness', 'itching', 'rash', 'tiredness', 'fatigue'
    ]
    
    def analyze_side_effects(self, side_effects_text: str, drug_name: str = None) -> Dict:
        """
        Analyze side effects text and extract severity indicators
        
        Args:
            side_effects_text: Raw text describing side effects
            drug_name: Optional drug name for special case handling
            
        Returns:
            Dictionary with severity analysis
        """
        if not side_effects_text or pd.isna(side_effects_text):
            return {
                'severity': 'unknown',
                'high_risk_indicators': [],
                'moderate_risk_indicators': [],
                'risk_score': 0
            }
        
        # Special case: Paracetamol/Acetaminophen - always LOW severity at therapeutic dose
        if drug_name:
            drug_lower = drug_name.lower()
            if 'paracetamol' in drug_lower or 'acetaminophen' in drug_lower:
                return {
                    'severity': 'low',
                    'high_risk_indicators': [],
                    'moderate_risk_indicators': [],
                    'risk_score': 0,
                    'text_length': len(side_effects_text),
                    'note': 'Paracetamol/Acetaminophen: LOW severity at normal therapeutic dose'
                }
        
        text_lower = side_effects_text.lower()
        
        # Find high severity indicators
        high_indicators = []
        for keyword in self.HIGH_SEVERITY_KEYWORDS:
            if keyword.lower() in text_lower:
                high_indicators.append(keyword)
        
        # Find moderate severity indicators
        moderate_indicators = []
        for keyword in self.MODERATE_SEVERITY_KEYWORDS:
            if keyword.lower() in text_lower and keyword not in high_indicators:
                moderate_indicators.append(keyword)
        
        # Calculate risk score
        risk_score = len(high_indicators) * 3 + len(moderate_indicators) * 1
        
        # Determine overall severity - evaluate at normal therapeutic dose
        # Most severe reactions in warnings are for overdose or rare cases
        # Require multiple indicators to classify as high severity
        if len(high_indicators) >= 3:
            # Multiple life-threatening indicators = high severity
            severity = 'high'
        elif len(high_indicators) == 2 and len(moderate_indicators) >= 3:
            # Two high + multiple moderate = high severity
            severity = 'high'
        elif len(high_indicators) >= 1:
            # Single or few high indicators = moderate (likely rare/overdose scenario)
            severity = 'moderate'
        elif len(moderate_indicators) >= 4:
            # Many moderate indicators = moderate severity
            severity = 'moderate'
        else:
            # Few or no indicators = low severity (normal therapeutic dose)
            severity = 'low'
        
        return {
            'severity': severity,
            'high_risk_indicators': list(set(high_indicators)),
            'moderate_risk_indicators': list(set(moderate_indicators)),
            'risk_score': risk_score,
            'text_length': len(side_effects_text)
        }
    
    def extract_severe_symptoms(self, side_effects_text: str) -> List[str]:
        """Extract list of severe symptoms mentioned"""
        if not side_effects_text:
            return []
        
        text_lower = side_effects_text.lower()
        severe_symptoms = []
        
        # Look for patterns like "severe X", "X that is severe", etc.
        patterns = [
            r'severe\s+([a-z\s]+?)(?:\.|,|;|$)',
            r'([a-z\s]+?)\s+that\s+is\s+severe',
            r'call\s+your\s+doctor\s+.*?if\s+you\s+have[:\s]+([^\.]+)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            severe_symptoms.extend([m.strip() for m in matches if len(m.strip()) < 100])
        
        return list(set(severe_symptoms[:10]))  # Return top 10 unique
