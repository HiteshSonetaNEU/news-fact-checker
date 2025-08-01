from crewai import Agent, Task
from typing import List, Dict
import re
import time
import numpy as np

class FactVerifierAgent:
    def __init__(self):
        self.agent = Agent(
            role='Fact Verifier',
            goal='Cross-reference claims across multiple sources to determine accuracy with high precision',
            backstory="""You are a meticulous fact-checker with a background in investigative journalism. 
                        You excel at comparing information across sources, identifying inconsistencies, 
                        and determining the veracity of claims. You understand the importance of evidence-based 
                        conclusions and always provide detailed reasoning for your assessments. You continuously
                        improve your verification methods based on feedback and results.""",
            memory=True,
            verbose=True,
            max_iter=3,
            step_callback=self.step_callback
        )
        
        # Enhanced memory system for verification patterns
        self.verification_memory = {
            'claim_patterns': {},  # Pattern -> success rate mapping
            'source_reliability_learned': {},  # Domain -> reliability score from experience
            'verification_strategies': {
                'cross_reference_threshold': 2,
                'confidence_calculation_weights': {
                    'source_agreement': 0.4,
                    'source_quality': 0.3,
                    'evidence_strength': 0.2,
                    'context_completeness': 0.1
                }
            },
            'historical_accuracy': []  # Track accuracy over time
        }
        
        # Communication protocol
        self.inter_agent_messages = []
        
    def step_callback(self, step):
        """Enhanced step callback for learning and communication"""
        self.inter_agent_messages.append({
            'timestamp': time.time(),
            'action': step.action,
            'observation': step.observation,
            'confidence': getattr(step, 'confidence', 0.5)
        })
        
        # Learn from verification patterns
        self._update_verification_patterns(step)

    def _update_verification_patterns(self, step):
        """Update verification patterns based on step results"""
        if 'verify' in step.action.lower() or 'cross-reference' in step.action.lower():
            # Extract pattern from successful verifications
            if 'confirmed' in step.observation.lower() or 'verified' in step.observation.lower():
                pattern_key = self._extract_verification_pattern(step.action)
                if pattern_key:
                    if pattern_key not in self.verification_memory['claim_patterns']:
                        self.verification_memory['claim_patterns'][pattern_key] = []
                    self.verification_memory['claim_patterns'][pattern_key].append(1.0)  # Success
            else:
                # Learn from failures too
                pattern_key = self._extract_verification_pattern(step.action)
                if pattern_key:
                    if pattern_key not in self.verification_memory['claim_patterns']:
                        self.verification_memory['claim_patterns'][pattern_key] = []
                    self.verification_memory['claim_patterns'][pattern_key].append(0.0)  # Failure

    def _extract_verification_pattern(self, action: str) -> str:
        """Extract verification pattern from action"""
        # Simplified pattern extraction
        if 'statistical' in action.lower():
            return 'statistical_claim'
        elif 'date' in action.lower() or 'time' in action.lower():
            return 'temporal_claim'
        elif 'person' in action.lower() or 'quote' in action.lower():
            return 'attribution_claim'
        else:
            return 'general_claim'

    def create_adaptive_verification_task(self, claim: str, sources_data: List[Dict], orchestration_plan: Dict):
        """Create verification task that adapts based on learned patterns and communication from source hunter"""
        
        # Receive communication from source hunter
        source_insights = sources_data[0] if sources_data else {}
        recommended_approach = source_insights.get('recommended_verification_approach', 'standard')
        
        # Adapt verification strategy based on memory
        claim_pattern = self._extract_verification_pattern(claim)
        if claim_pattern in self.verification_memory['claim_patterns']:
            pattern_success_rate = np.mean(self.verification_memory['claim_patterns'][claim_pattern])
            if pattern_success_rate < 0.6:
                verification_intensity = "HIGH"  # Use more rigorous approach for difficult patterns
            else:
                verification_intensity = "STANDARD"
        else:
            verification_intensity = "STANDARD"
            
        cross_ref_threshold = orchestration_plan['agent_allocation']['fact_verifier']['cross_reference_threshold']
        
        return Task(
            description=f"""
            Verify claim: "{claim}"
            
            ADAPTIVE VERIFICATION STRATEGY:
            - Intensity: {verification_intensity}
            - Pattern type: {claim_pattern}
            - Recommended approach from source hunter: {recommended_approach}
            - Cross-reference threshold: {cross_ref_threshold} sources minimum
            - Confidence threshold: {orchestration_plan['confidence_threshold']}
            
            LEARNED OPTIMIZATION:
            - Apply successful patterns from memory
            - Use enhanced weights: {self.verification_memory['verification_strategies']['confidence_calculation_weights']}
            - Focus on evidence types that have proven reliable
            
            COMMUNICATION REQUIREMENTS:
            - Report verification confidence to bias analyzer
            - Share source reliability assessments with controller
            - Escalate contradictions to controller for resolution
            - Provide feedback on source hunter's source selection
            
            VERIFICATION PROTOCOL:
            1. Cross-reference across minimum {cross_ref_threshold} sources
            2. Assess evidence quality and methodology
            3. Calculate confidence using learned weights
            4. Identify any contradictions or gaps
            5. Provide reliability feedback for future improvements
            """,
            agent=self.agent,
            expected_output="Detailed verification with confidence score, evidence assessment, and inter-agent feedback"
        )

    def calculate_enhanced_confidence_score(self, verification_data: Dict) -> float:
        """Enhanced confidence calculation using learned weights"""
        weights = self.verification_memory['verification_strategies']['confidence_calculation_weights']
        
        factors = {
            'source_agreement': verification_data.get('agreement_ratio', 0.5),
            'source_quality': verification_data.get('avg_source_quality', 0.5),
            'evidence_strength': verification_data.get('evidence_quality', 0.5),
            'context_completeness': verification_data.get('context_score', 0.5)
        }
        
        # Weighted confidence calculation
        confidence = sum(factors[key] * weights[key] for key in factors)
        
        # Apply learned adjustments based on claim pattern
        claim_pattern = verification_data.get('claim_pattern', 'general_claim')
        if claim_pattern in self.verification_memory['claim_patterns']:
            pattern_reliability = np.mean(self.verification_memory['claim_patterns'][claim_pattern])
            confidence *= (0.8 + (pattern_reliability * 0.4))  # Adjust based on pattern success
            
        return min(100, max(0, confidence * 100))

    def provide_feedback_to_source_hunter(self, verification_result: Dict) -> Dict:
        """Provide feedback to source hunter for improvement"""
        feedback = {
            'timestamp': time.time(),
            'from_agent': 'fact_verifier',
            'to_agent': 'source_hunter',
            'message_type': 'verification_feedback',
            'feedback': {
                'source_quality_assessment': verification_result.get('source_quality_scores', {}),
                'verification_challenges': verification_result.get('challenges_encountered', []),
                'recommended_source_improvements': self._generate_source_recommendations(verification_result),
                'future_search_guidance': self._generate_search_guidance(verification_result)
            }
        }
        
        self.inter_agent_messages.append(feedback)
        return feedback

    def _generate_source_recommendations(self, verification_result: Dict) -> List[str]:
        """Generate recommendations for source hunter improvement"""
        recommendations = []
        
        if verification_result.get('avg_source_quality', 0) < 0.7:
            recommendations.append("Prioritize higher credibility sources")
            
        if verification_result.get('source_diversity', 0) < 0.6:
            recommendations.append("Seek more diverse perspectives")
            
        if len(verification_result.get('contradictions', [])) > 2:
            recommendations.append("Include more fact-checking sources to resolve conflicts")
            
        return recommendations

    def _generate_search_guidance(self, verification_result: Dict) -> Dict:
        """Generate specific search guidance based on verification experience"""
        return {
            'preferred_source_types': verification_result.get('most_reliable_source_types', []),
            'search_term_effectiveness': verification_result.get('effective_search_terms', []),
            'avoid_source_patterns': verification_result.get('unreliable_patterns', [])
        }