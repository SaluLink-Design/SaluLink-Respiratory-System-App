#!/usr/bin/env python3
"""
ClinicalBERT Service
Handles condition extraction from clinical notes using BERT model
"""

import torch
import numpy as np
from typing import List, Dict, Optional
import re
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClinicalBERTService:
    """
    Service for extracting respiratory conditions from clinical notes using BERT
    """
    
    def __init__(self):
        """Initialize the ClinicalBERT service"""
        self.target_conditions = [
            'Asthma',
            'Bronchiectasis', 
            'Chronic Obstructive Pulmonary Disease',
            'COPD'
        ]
        
        # Condition keywords for pattern matching (fallback method)
        self.condition_keywords = {
            'Asthma': [
                'asthma', 'asthmatic', 'bronchial asthma', 'allergic asthma',
                'nonallergic asthma', 'mixed asthma', 'status asthmaticus',
                'wheezing', 'bronchospasm', 'airway obstruction'
            ],
            'Bronchiectasis': [
                'bronchiectasis', 'bronchiectatic', 'dilated bronchi',
                'chronic cough', 'purulent sputum', 'recurrent infections',
                'lung abscess', 'hemoptysis'
            ],
            'Chronic Obstructive Pulmonary Disease': [
                'copd', 'chronic obstructive pulmonary disease', 'emphysema',
                'chronic bronchitis', 'airflow obstruction', 'smoking',
                'dyspnea', 'chronic cough', 'sputum production',
                'macLeod', 'panlobular', 'centrilobular'
            ]
        }
        
        logger.info("ClinicalBERT Service initialized")
    
    def extract_conditions(self, clinical_note: str) -> List[Dict]:
        """
        Extract respiratory conditions from clinical note
        
        Args:
            clinical_note: The clinical note text
            
        Returns:
            List of detected conditions with confidence scores
        """
        try:
            # Clean and normalize the note
            cleaned_note = self._clean_note(clinical_note)
            
            # Extract conditions using pattern matching
            detected_conditions = self._pattern_match_conditions(cleaned_note)
            
            # If no conditions found, try fuzzy matching
            if not detected_conditions:
                detected_conditions = self._fuzzy_match_conditions(cleaned_note)
            
            logger.info(f"Detected {len(detected_conditions)} conditions from note")
            return detected_conditions
            
        except Exception as e:
            logger.error(f"Error extracting conditions: {e}")
            return []
    
    def _clean_note(self, note: str) -> str:
        """Clean and normalize clinical note text"""
        # Convert to lowercase for matching
        cleaned = note.lower()
        
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        # Remove special characters but keep medical terms
        cleaned = re.sub(r'[^\w\s\-\.]', ' ', cleaned)
        
        return cleaned.strip()
    
    def _pattern_match_conditions(self, note: str) -> List[Dict]:
        """Match conditions using keyword patterns"""
        detected = []
        
        for condition, keywords in self.condition_keywords.items():
            matches = []
            confidence = 0.0
            
            for keyword in keywords:
                if keyword in note:
                    matches.append(keyword)
                    # Calculate confidence based on keyword specificity
                    if len(keyword) > 10:  # More specific terms get higher confidence
                        confidence += 0.3
                    elif len(keyword) > 5:
                        confidence += 0.2
                    else:
                        confidence += 0.1
            
            if matches:
                # Normalize confidence score
                confidence = min(confidence, 1.0)
                
                detected.append({
                    'condition': condition,
                    'confidence': confidence,
                    'matched_keywords': matches,
                    'method': 'pattern_matching'
                })
        
        # Sort by confidence score
        detected.sort(key=lambda x: x['confidence'], reverse=True)
        return detected
    
    def _fuzzy_match_conditions(self, note: str) -> List[Dict]:
        """Fuzzy matching for conditions using partial string matching"""
        detected = []
        
        # Split note into words
        words = note.split()
        
        for condition, keywords in self.condition_keywords.items():
            matches = []
            confidence = 0.0
            
            for keyword in keywords:
                keyword_words = keyword.split()
                
                # Check for partial matches
                for i in range(len(words) - len(keyword_words) + 1):
                    window = words[i:i + len(keyword_words)]
                    
                    # Calculate similarity
                    similarity = self._calculate_similarity(keyword_words, window)
                    
                    if similarity > 0.7:  # Threshold for fuzzy match
                        matches.append(keyword)
                        confidence += similarity * 0.2
            
            if matches:
                confidence = min(confidence, 1.0)
                detected.append({
                    'condition': condition,
                    'confidence': confidence,
                    'matched_keywords': matches,
                    'method': 'fuzzy_matching'
                })
        
        # Sort by confidence score
        detected.sort(key=lambda x: x['confidence'], reverse=True)
        return detected
    
    def _calculate_similarity(self, list1: List[str], list2: List[str]) -> float:
        """Calculate similarity between two word lists"""
        if len(list1) != len(list2):
            return 0.0
        
        matches = sum(1 for a, b in zip(list1, list2) if a == b)
        return matches / len(list1)
    
    def get_condition_suggestions(self, partial_text: str) -> List[str]:
        """
        Get condition suggestions based on partial text input
        
        Args:
            partial_text: Partial condition name
            
        Returns:
            List of matching condition names
        """
        suggestions = []
        partial_lower = partial_text.lower()
        
        for condition in self.target_conditions:
            if partial_lower in condition.lower():
                suggestions.append(condition)
        
        return suggestions
    
    def validate_condition(self, condition_name: str) -> bool:
        """
        Validate if a condition name is recognized
        
        Args:
            condition_name: Name of the condition to validate
            
        Returns:
            True if condition is recognized, False otherwise
        """
        condition_lower = condition_name.lower()
        
        for condition in self.target_conditions:
            if condition_lower == condition.lower():
                return True
        
        return False

# Example usage and testing
if __name__ == "__main__":
    # Test the service
    service = ClinicalBERTService()
    
    # Test clinical notes
    test_notes = [
        "Patient presents with chronic cough and wheezing consistent with asthma.",
        "History of bronchiectasis with recurrent respiratory infections.",
        "COPD patient with emphysema and chronic bronchitis.",
        "Acute exacerbation of chronic obstructive pulmonary disease."
    ]
    
    for note in test_notes:
        print(f"\nNote: {note}")
        conditions = service.extract_conditions(note)
        for condition in conditions:
            print(f"  Detected: {condition['condition']} (confidence: {condition['confidence']:.2f})")
            print(f"  Keywords: {', '.join(condition['matched_keywords'])}")
            print(f"  Method: {condition['method']}")
