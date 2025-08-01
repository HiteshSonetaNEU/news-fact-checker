from crewai import Agent, Task
from typing import Dict, List

class BiasAnalyzerAgent:
    def __init__(self):
        self.agent = Agent(
            role='Bias Analyzer',
            goal='Detect and analyze bias patterns in news sources and reporting',
            backstory="""You are a media literacy expert with a PhD in Communications and extensive experience 
                        in bias detection. You understand various forms of media bias including selection bias, 
                        framing bias, and confirmation bias. You can identify subtle language patterns that 
                        indicate bias and help readers understand different perspectives on news events.""",
            memory=True,
            verbose=True,
            max_iter=2
        )
    
    def create_bias_analysis_task(self, sources: List[Dict]):
        return Task(
            description=f"""
            Analyze bias patterns in the provided news sources.
            
            For each source, evaluate:
            
            1. **Language Bias**:
               - Emotional vs. neutral language
               - Loaded terms and adjectives
               - Subjective vs. objective reporting style
            
            2. **Selection Bias**:
               - What information is emphasized vs. minimized
               - What context is included or omitted
               - Whose voices are quoted or excluded
            
            3. **Framing Bias**:
               - How the story is presented (angle/perspective)
               - What aspects are highlighted in headlines
               - Causal relationships implied or stated
            
            4. **Source Attribution**:
               - Quality and diversity of sources quoted
               - Anonymous vs. named sources
               - Expert vs. opinion sources
            
            5. **Overall Assessment**:
               - Political lean (if detectable)
               - Reliability for fact-checking purposes
               - Recommendations for readers
            
            Bias Scale: LEFT_BIAS, SLIGHT_LEFT, CENTER, SLIGHT_RIGHT, RIGHT_BIAS, MIXED_BIAS
            """,
            agent=self.agent,
            expected_output="Bias analysis report for each source with overall assessment and recommendations"
        )

    def detect_emotional_language(self, text: str) -> Dict:
        """Helper method to detect emotional language patterns"""
        emotional_indicators = {
            'negative': ['devastating', 'shocking', 'outrageous', 'alarming', 'crisis'],
            'positive': ['amazing', 'incredible', 'fantastic', 'wonderful', 'breakthrough'],
            'loaded': ['failed', 'slammed', 'blasted', 'exposed', 'revealed']
        }
        
        results = {'negative': 0, 'positive': 0, 'loaded': 0}
        text_lower = text.lower()
        
        for category, words in emotional_indicators.items():
            results[category] = sum(1 for word in words if word in text_lower)
            
        return results