from crewai_tools import tool
import re
from typing import Dict, List, Tuple
from collections import Counter
import math

class BiasDetector:
    def __init__(self):
        # Bias indicator patterns
        self.emotional_words = {
            'negative_strong': ['devastating', 'shocking', 'outrageous', 'alarming', 'horrific', 'terrible'],
            'negative_mild': ['concerning', 'unfortunate', 'problematic', 'disappointing'],
            'positive_strong': ['amazing', 'incredible', 'fantastic', 'outstanding', 'remarkable'],
            'positive_mild': ['good', 'positive', 'encouraging', 'promising']
        }
        
        self.loaded_terms = [
            'failed', 'slammed', 'blasted', 'exposed', 'revealed', 'caught', 'forced',
            'admits', 'confesses', 'claims', 'alleges', 'insists', 'demands'
        ]
        
        self.hedge_words = [
            'possibly', 'might', 'could', 'may', 'allegedly', 'reportedly',
            'supposedly', 'apparently', 'seems', 'appears'
        ]
        
        self.authority_bias = [
            'expert says', 'studies show', 'research proves', 'scientists confirm',
            'according to experts', 'data shows', 'evidence suggests'
        ]

    def analyze_bias_patterns(self, text: str) -> Dict:
        """Comprehensive bias analysis of text"""
        text_lower = text.lower()
        word_count = len(text.split())
        
        results = {
            'emotional_language': self._count_emotional_language(text_lower),
            'loaded_language': self._count_loaded_language(text_lower),
            'hedge_words': self._count_hedge_words(text_lower),
            'authority_appeals': self._count_authority_appeals(text_lower),
            'quotation_balance': self._analyze_quotation_balance(text),
            'factual_vs_opinion': self._assess_factual_content(text),
            'bias_score': 0,
            'bias_level': 'NEUTRAL',
            'detected_patterns': []
        }
        
        # Calculate overall bias score
        results['bias_score'] = self._calculate_bias_score(results, word_count)
        results['bias_level'] = self._determine_bias_level(results['bias_score'])
        results['detected_patterns'] = self._identify_patterns(results)
        
        return results

    def _count_emotional_language(self, text: str) -> Dict:
        """Count emotional language indicators"""
        counts = {'negative_strong': 0, 'negative_mild': 0, 'positive_strong': 0, 'positive_mild': 0}
        
        for category, words in self.emotional_words.items():
            counts[category] = sum(1 for word in words if word in text)
            
        return counts

    def _count_loaded_language(self, text: str) -> int:
        """Count loaded/charged language"""
        return sum(1 for term in self.loaded_terms if term in text)

    def _count_hedge_words(self, text: str) -> int:
        """Count hedge words that indicate uncertainty"""
        return sum(1 for word in self.hedge_words if word in text)

    def _count_authority_appeals(self, text: str) -> int:
        """Count appeals to authority"""
        return sum(1 for phrase in self.authority_bias if phrase in text)

    def _analyze_quotation_balance(self, text: str) -> Dict:
        """Analyze balance and attribution of quotes"""
        quotes = re.findall(r'"([^"]*)"', text)
        
        # Simple analysis of quote sources
        attribution_patterns = [
            r'(?:said|stated|told|according to)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:said|stated|told)'
        ]
        
        attributed_quotes = 0
        for pattern in attribution_patterns:
            attributed_quotes += len(re.findall(pattern, text))
        
        return {
            'total_quotes': len(quotes),
            'attributed_quotes': attributed_quotes,
            'attribution_ratio': attributed_quotes / max(len(quotes), 1)
        }

    def _assess_factual_content(self, text: str) -> Dict:
        """Assess ratio of factual vs. opinion content"""
        factual_indicators = ['data shows', 'study found', 'research indicates', 'statistics reveal', 
                             'according to', 'reported', 'documented', 'confirmed']
        opinion_indicators = ['believes', 'thinks', 'feels', 'opinion', 'view', 'perspective', 
                             'suggests', 'argues', 'claims']
        
        factual_count = sum(1 for indicator in factual_indicators if indicator in text.lower())
        opinion_count = sum(1 for indicator in opinion_indicators if indicator in text.lower())
        
        total = factual_count + opinion_count
        
        return {
            'factual_indicators': factual_count,
            'opinion_indicators': opinion_count,
            'factual_ratio': factual_count / max(total, 1)
        }

    def _calculate_bias_score(self, analysis: Dict, word_count: int) -> float:
        """Calculate overall bias score (0-100, where 50 is neutral)"""
        if word_count == 0:
            return 50
            
        # Normalize counts by word count
        emotional_total = sum(analysis['emotional_language'].values())
        emotional_density = (emotional_total / word_count) * 100
        
        loaded_density = (analysis['loaded_language'] / word_count) * 100
        hedge_density = (analysis['hedge_words'] / word_count) * 100
        
        # Calculate bias components
        emotional_bias = min(25, emotional_density * 5)  # Cap at 25 points
        loaded_bias = min(20, loaded_density * 10)       # Cap at 20 points
        attribution_bias = max(0, 15 - (analysis['quotation_balance']['attribution_ratio'] * 15))
        factual_bias = max(0, 15 - (analysis['factual_vs_opinion']['factual_ratio'] * 15))
        
        # Hedge words can indicate good journalism (qualifying statements)
        hedge_adjustment = min(5, hedge_density * 2)
        
        total_bias = emotional_bias + loaded_bias + attribution_bias + factual_bias - hedge_adjustment
        
        # Convert to 0-100 scale where 50 is neutral
        bias_score = 50 + total_bias
        
        return min(100, max(0, bias_score))

    def _determine_bias_level(self, score: float) -> str:
        """Determine bias level based on score"""
        if score < 30:
            return "HIGHLY_FACTUAL"
        elif score < 40:
            return "MOSTLY_FACTUAL"
        elif score < 60:
            return "MIXED"
        elif score < 70:
            return "SOMEWHAT_BIASED"
        else:
            return "HIGHLY_BIASED"

    def _identify_patterns(self, analysis: Dict) -> List[str]:
        """Identify specific bias patterns detected"""
        patterns = []
        
        emotional = analysis['emotional_language']
        if emotional['negative_strong'] > 2:
            patterns.append("High negative emotional language")
        if emotional['positive_strong'] > 2:
            patterns.append("High positive emotional language")
            
        if analysis['loaded_language'] > 3:
            patterns.append("Frequent loaded language")
            
        if analysis['quotation_balance']['attribution_ratio'] < 0.5:
            patterns.append("Poor quote attribution")
            
        if analysis['factual_vs_opinion']['factual_ratio'] < 0.3:
            patterns.append("Opinion-heavy content")
            
        return patterns

# Initialize detector instance
bias_detector = BiasDetector()

@tool("bias_detection_tool")
def bias_detection_tool(text: str) -> Dict:
    """
    Custom tool to detect bias patterns in news text.
    
    Analyzes:
    - Emotional language usage
    - Loaded/charged terminology
    - Quote attribution quality
    - Factual vs. opinion content ratio
    - Overall bias indicators
    
    Returns comprehensive bias analysis with score and patterns.
    """
    return bias_detector.analyze_bias_patterns(text)

@tool("source_credibility_checker")
def source_credibility_checker(domain: str, article_data: Dict) -> Dict:
    """
    Assess source credibility based on domain and article characteristics.
    """
    try:
        # Domain-based credibility
        credibility_tiers = {
            'tier_1': ['reuters.com', 'ap.org', 'bbc.com', 'npr.org', 'pbs.org'],
            'tier_2': ['wsj.com', 'nytimes.com', 'washingtonpost.com', 'politico.com'],
            'tier_3': ['cnn.com', 'foxnews.com', 'msnbc.com', 'abcnews.go.com', 'cbsnews.com'],
            'fact_checkers': ['snopes.com', 'factcheck.org', 'politifact.com']
        }
        
        domain_score = 50  # Default neutral score
        
        if any(domain.endswith(site) for site in credibility_tiers['fact_checkers']):
            domain_score = 95
        elif any(domain.endswith(site) for site in credibility_tiers['tier_1']):
            domain_score = 90
        elif any(domain.endswith(site) for site in credibility_tiers['tier_2']):
            domain_score = 80
        elif any(domain.endswith(site) for site in credibility_tiers['tier_3']):
            domain_score = 70
        
        # Article quality indicators
        content_quality = 50
        if article_data.get('word_count', 0) > 500:
            content_quality += 10
        if article_data.get('title', '').count('?') == 0:  # Non-clickbait titles
            content_quality += 10
        if '"' in article_data.get('content', ''):  # Has quotes
            content_quality += 10
            
        # Final credibility score
        final_score = (domain_score * 0.7) + (content_quality * 0.3)
        
        credibility_level = "HIGH" if final_score >= 80 else "MEDIUM" if final_score >= 60 else "LOW"
        
        return {
            'domain': domain,
            'credibility_score': round(final_score, 1),
            'credibility_level': credibility_level,
            'domain_tier': next((tier for tier, domains in credibility_tiers.items() 
                               if any(domain.endswith(site) for site in domains)), 'unknown'),
            'quality_indicators': {
                'sufficient_length': article_data.get('word_count', 0) > 500,
                'has_quotes': '"' in article_data.get('content', ''),
                'non_clickbait': article_data.get('title', '').count('?') == 0
            }
        }
        
    except Exception as e:
        return {'error': f'Credibility check failed: {str(e)}'}