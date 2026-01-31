"""
Drug Lookup Tool - Searches the drug dataset by name
"""
import pandas as pd
import os
from typing import Optional, Dict, List

# Path to the dataset
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(_BASE_DIR, "data", "drugs_side_effects_drugs_com.csv")

class DrugLookup:
    """Tool for looking up drug information from the dataset"""
    
    def __init__(self):
        """Initialize and load the drug dataset"""
        self.df = None
        self._load_dataset()
    
    def _load_dataset(self):
        """Load the CSV dataset into memory"""
        try:
            self.df = pd.read_csv(DATA_PATH)
            # Normalize drug names for better matching
            self.df['drug_name_lower'] = self.df['drug_name'].str.lower()
            self.df['generic_name_lower'] = self.df['generic_name'].fillna('').str.lower()
        except Exception as e:
            raise FileNotFoundError(f"Could not load dataset from {DATA_PATH}: {e}")
    
    def search_drug(self, drug_name: str) -> Optional[Dict]:
        """
        Search for a drug by name (brand or generic)
        
        Args:
            drug_name: Name of the drug to search for
            
        Returns:
            Dictionary with drug information or None if not found
        """
        if self.df is None:
            self._load_dataset()
        
        drug_name_lower = drug_name.lower().strip()
        
        # Search in drug_name and generic_name
        # Prioritize exact matches first, then partial matches
        exact_matches = self.df[
            (self.df['drug_name_lower'] == drug_name_lower) |
            (self.df['generic_name_lower'] == drug_name_lower)
        ]
        
        if not exact_matches.empty:
            drug = exact_matches.iloc[0]
        else:
            # Fall back to partial matches
            partial_matches = self.df[
                (self.df['drug_name_lower'].str.contains(drug_name_lower, na=False)) |
                (self.df['generic_name_lower'].str.contains(drug_name_lower, na=False))
            ]
            
            if partial_matches.empty:
                return None
            
            # Return the first partial match
            drug = partial_matches.iloc[0]
        
        return {
            'drug_name': drug['drug_name'],
            'generic_name': drug.get('generic_name', ''),
            'side_effects': drug.get('side_effects', ''),
            'pregnancy_category': drug.get('pregnancy_category', ''),
            'csa': drug.get('csa', ''),
            'alcohol': drug.get('alcohol', ''),
            'rx_otc': drug.get('rx_otc', ''),
            'drug_classes': drug.get('drug_classes', ''),
            'brand_names': drug.get('brand_names', ''),
            'rating': drug.get('rating', ''),
            'activity': drug.get('activity', ''),
            'medical_condition': drug.get('medical_condition', '')
        }
    
    def search_multiple(self, drug_names: List[str]) -> List[Dict]:
        """Search for multiple drugs"""
        results = []
        for drug_name in drug_names:
            result = self.search_drug(drug_name)
            if result:
                results.append(result)
        return results
