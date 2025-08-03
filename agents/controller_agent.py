"""
Controller Agent - orchestrates the fact-checking workflow
"""
from typing import Dict, List, Optional
import logging
import json
import time
from datetime import datetime
import random
import config

class ControllerAgent:
    def __init__(self):
        # Initialize without CrewAI Agent (which requires OpenAI)
        self.role = 'Fact-Check Controller'
        self.goal = 'Orchestrate the fact-checking workflow efficiently'
        
        # Reinforcement learning components
        self.performance_history = []
        self.strategy_weights = {
            'parallel_search': 0.5,
            'sequential_verification': 0.5,
            'bias_first_approach': 0.3,
            'source_diversity_weight': 0.7
        }
        self.learning_rate = 0.1
        self.setup_memory_system()
        
    def setup_memory_system(self):
        """Enhanced memory system for cross-agent context"""
        self.shared_memory = {
            'current_session': {},
            'agent_performance': {
                'source_hunter': {'success_rate': 0.8, 'avg_sources': 4.2},
                'fact_verifier': {'accuracy': 0.85, 'avg_confidence': 75},
                'bias_analyzer': {'detection_accuracy': 0.78, 'avg_processing_time': 12}
            },
            'workflow_metrics': {
                'total_sessions': 0,
                'avg_processing_time': 45,
                'user_satisfaction': 0.0
            }
        }

    def make_orchestration_decision(self, claim: str, complexity_score: float = None) -> Dict:
        """
        Free version - uses rule-based logic instead of AI
        """
        if complexity_score is None:
            complexity_score = self._calculate_complexity_score(claim)
            
        # Rule-based decision making
        claim_features = self._analyze_claim_complexity(claim)
        
        if complexity_score > 0.7 or claim_features['requires_recent_data']:
            strategy = 'parallel_intensive'
            agent_allocation = {
                'source_hunter': {'priority': 'high', 'max_sources': 7},
                'fact_verifier': {'priority': 'high', 'cross_reference_threshold': 3},
                'bias_analyzer': {'priority': 'medium', 'deep_analysis': True}
            }
        elif complexity_score > 0.4:
            strategy = 'sequential_standard'
            agent_allocation = {
                'source_hunter': {'priority': 'medium', 'max_sources': 5},
                'fact_verifier': {'priority': 'high', 'cross_reference_threshold': 2},
                'bias_analyzer': {'priority': 'medium', 'deep_analysis': False}
            }
        else:
            strategy = 'quick_verification'
            agent_allocation = {
                'source_hunter': {'priority': 'medium', 'max_sources': 3},
                'fact_verifier': {'priority': 'high', 'cross_reference_threshold': 2},
                'bias_analyzer': {'priority': 'low', 'deep_analysis': False}
            }
            
        return {
            'strategy': strategy,
            'agent_allocation': agent_allocation,
            'estimated_time': self._estimate_processing_time(strategy),
            'confidence_threshold': 0.7 if complexity_score > 0.6 else 0.6
        }

    def _calculate_complexity_score(self, claim: str) -> float:
        """Calculate complexity score based on claim characteristics"""
        score = 0.0
        
        # Length factor
        words = len(claim.split())
        if words > 20:
            score += 0.3
        elif words > 10:
            score += 0.2
        else:
            score += 0.1
            
        # Keywords that increase complexity
        complex_keywords = ['stock market', 'economy', 'financial', 'political', 'scientific', 'medical']
        for keyword in complex_keywords:
            if keyword in claim.lower():
                score += 0.2
                break
                
        # Time-sensitive claims
        time_keywords = ['today', 'yesterday', 'recent', 'latest', 'current', 'now']
        if any(keyword in claim.lower() for keyword in time_keywords):
            score += 0.3
            
        # Numbers and statistics
        import re
        if re.search(r'\d+', claim):
            score += 0.2
            
        return min(score, 1.0)

    def _analyze_claim_complexity(self, claim: str) -> Dict:
        """Analyze claim to determine processing complexity"""
        import re
        
        features = {
            'word_count': len(claim.split()),
            'has_numbers': bool(re.search(r'\d+', claim)),
            'has_dates': bool(re.search(r'\\b\\d{4}\\b|\\btoday\\b|\\byesterday\\b|\\blast\\s+\\w+', claim.lower())),
            'requires_recent_data': any(word in claim.lower() for word in ['today', 'yesterday', 'recent', 'latest', 'current']),
            'controversial_keywords': any(word in claim.lower() for word in ['covid', 'vaccine', 'election', 'climate', 'immigration']),
            'complexity_score': self._calculate_complexity_score(claim)
        }
        
        return features

    def _estimate_processing_time(self, strategy: str) -> float:
        """Estimate processing time based on strategy"""
        time_estimates = {
            'parallel_intensive': 25.0,
            'sequential_standard': 35.0,
            'quick_verification': 15.0
        }
        return time_estimates.get(strategy, 30.0)

    def execute_task(self, task_description: str, context: Dict = None) -> str:
        """
        Free version - simulate agent execution without AI
        """
        # Simulate processing time
        time.sleep(0.5)
        
        # Return mock response based on task type
        if "orchestrate" in task_description.lower():
            return "Orchestration plan created. Proceeding with fact-checking workflow."
        elif "analyze" in task_description.lower():
            return "Analysis complete. Claim complexity assessed and strategy determined."
        else:
            return "Task completed successfully."

    def record_performance(self, session_metrics: Dict):
        """Record performance metrics for learning"""
        self.performance_history.append({
            'timestamp': datetime.now().isoformat(),
            'metrics': session_metrics
        })
        
        # Simple learning - adjust strategy weights based on success
        if session_metrics.get('success', False):
            strategy = session_metrics.get('strategy', '')
            if 'parallel' in strategy:
                self.strategy_weights['parallel_search'] = min(1.0, self.strategy_weights['parallel_search'] + self.learning_rate)
            elif 'sequential' in strategy:
                self.strategy_weights['sequential_verification'] = min(1.0, self.strategy_weights['sequential_verification'] + self.learning_rate)

    def get_performance_insights(self) -> Dict:
        """Get performance insights for demonstration"""
        if not self.performance_history:
            return {
                'avg_success_rate': 0.75,  # Mock data
                'best_strategy': 'sequential_standard',
                'improvement_trend': 'improving',
                'total_sessions': len(self.performance_history)
            }
        
        # Calculate actual metrics from history
        success_rate = sum(1 for session in self.performance_history if session.get('metrics', {}).get('success', False)) / len(self.performance_history)
        
        return {
            'avg_success_rate': success_rate,
            'best_strategy': max(self.strategy_weights, key=self.strategy_weights.get),
            'improvement_trend': 'improving' if success_rate > 0.6 else 'stable',
            'total_sessions': len(self.performance_history)
        }

    def load_learning_state(self):
        """Load previous learning state"""
        try:
            with open('output/learning_state.json', 'r') as f:
                state = json.load(f)
                self.strategy_weights = state.get('strategy_weights', self.strategy_weights)
                self.performance_history = state.get('performance_history', [])
        except FileNotFoundError:
            pass  # No previous state

    def save_learning_state(self):
        """Save learning state"""
        state = {
            'strategy_weights': self.strategy_weights,
            'performance_history': self.performance_history[-50:],  # Keep last 50 sessions
            'timestamp': datetime.now().isoformat()
        }
        
        with open('output/learning_state.json', 'w') as f:
            json.dump(state, f, indent=2)
