"""
Bias Analyzer Agent - analyzes bias in sources and claims
"""
import time
from typing import List, Dict
import config

class BiasAnalyzerAgent:
    def __init__(self):
        self.role = 'Bias Analyzer'
        self.goal = 'Analyze bias in sources and claims'
        
    def execute_task(self, claim: str, sources: List[Dict]) -> Dict:
        """Analyze bias without requiring API keys"""
        # Simulate processing time
        time.sleep(config.PROCESSING_TIMES["bias_analyzer"])
        
        # Simple rule-based bias detection
        bias_score = 0
        bias_indicators = []
        
        # Check for loaded language
        loaded_words = ['devastating', 'terrible', 'amazing', 'incredible', 'shocking']
        for word in loaded_words:
            if word in claim.lower():
                bias_score += 2
                bias_indicators.append(f"Loaded language: '{word}'")
        
        # Check source diversity
        if len(set(source.get('url', '').split('/')[2] for source in sources)) < 2:
            bias_score += 1
            bias_indicators.append("Limited source diversity")
        
        # Determine bias level
        if bias_score >= 4:
            bias_level = "HIGH"
        elif bias_score >= 2:
            bias_level = "MEDIUM"
        else:
            bias_level = "LOW"
        
        return {
            'bias_analysis': {
                'bias_level': bias_level,
                'bias_score': bias_score,
                'indicators': bias_indicators,
                'source_credibility_avg': sum(s.get('credibility', 0.7) for s in sources) / len(sources) if sources else 0.7
            },
            'execution_time': config.PROCESSING_TIMES["bias_analyzer"],
            'success': True
        }
