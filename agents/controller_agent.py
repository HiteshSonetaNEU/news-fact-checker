from crewai import Agent, Task
from typing import Dict, List, Optional
import logging
import json
import time
from datetime import datetime
import numpy as np

class ControllerAgent:
    def __init__(self):
        self.agent = Agent(
            role='Fact-Check Controller',
            goal='Orchestrate the fact-checking workflow efficiently and ensure comprehensive verification',
            backstory="""You are an experienced news editor with 15 years of experience in fact-checking and 
                        journalism. You excel at coordinating teams, prioritizing tasks, and ensuring accuracy 
                        in reporting. You understand the importance of diverse sources and unbiased analysis.
                        You continuously learn from each fact-checking session to improve future performance.""",
            memory=True,
            verbose=True,
            max_iter=5,
            allow_delegation=True
        )
        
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

    def make_orchestration_decision(self, claim: str, complexity_score: float) -> Dict:
        """
        Advanced decision-making logic with reinforcement learning
        """
        # Analyze claim complexity
        claim_features = self._analyze_claim_complexity(claim)
        
        # Decide execution strategy based on learned weights and claim features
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

    def _analyze_claim_complexity(self, claim: str) -> Dict:
        """Analyze claim to determine processing complexity"""
        import re
        
        features = {
            'word_count': len(claim.split()),
            'has_numbers': bool(re.search(r'\d+', claim)),
            'has_dates': bool(re.search(r'\b\d{4}\b|\btoday\b|\byesterday\b|\blast\s+\w+', claim.lower())),
            'requires_recent_data': any(word in claim.lower() for word in ['today', 'yesterday', 'recent', 'latest', 'current']),
            'controversial_keywords': any(word in claim.lower() for word in ['covid', 'vaccine', 'election', 'climate', 'immigration']),
            'complexity_score': 0
        }
        
        # Calculate complexity score
        score = 0.1  # Base complexity
        if features['word_count'] > 15: score += 0.2
        if features['has_numbers']: score += 0.2
        if features['has_dates']: score += 0.3
        if features['requires_recent_data']: score += 0.3
        if features['controversial_keywords']: score += 0.4
        
        features['complexity_score'] = min(1.0, score)
        return features

    def _estimate_processing_time(self, strategy: str) -> int:
        """Estimate processing time based on strategy"""
        time_estimates = {
            'quick_verification': 30,
            'sequential_standard': 45,
            'parallel_intensive': 60
        }
        return time_estimates.get(strategy, 45)

    def update_performance_metrics(self, session_result: Dict):
        """
        Reinforcement learning: Update strategy weights based on performance
        """
        success_score = self._calculate_session_success(session_result)
        processing_time = session_result.get('execution_time', 0)
        user_feedback = session_result.get('user_satisfaction', 0.5)  # 0-1 scale
        
        # Update performance history
        self.performance_history.append({
            'timestamp': datetime.now().isoformat(),
            'success_score': success_score,
            'processing_time': processing_time,
            'strategy_used': session_result.get('strategy', 'unknown'),
            'user_satisfaction': user_feedback
        })
        
        # Reinforcement learning: Adjust strategy weights
        if success_score > 0.8 and processing_time < 60:
            # Reward successful strategies
            strategy = session_result.get('strategy', 'sequential_standard')
            if strategy == 'parallel_intensive':
                self.strategy_weights['parallel_search'] += self.learning_rate * success_score
            elif strategy == 'sequential_standard':
                self.strategy_weights['sequential_verification'] += self.learning_rate * success_score
                
        elif success_score < 0.5 or processing_time > 90:
            # Penalize poor performance
            strategy = session_result.get('strategy', 'sequential_standard')
            if strategy == 'parallel_intensive':
                self.strategy_weights['parallel_search'] -= self.learning_rate * (1 - success_score)
            
        # Normalize weights
        total_weight = sum(self.strategy_weights.values())
        for key in self.strategy_weights:
            self.strategy_weights[key] /= total_weight
            
        # Save learning progress
        self._save_learning_state()

    def _calculate_session_success(self, session_result: Dict) -> float:
        """Calculate success score for reinforcement learning"""
        factors = {
            'verification_confidence': session_result.get('confidence_score', 50) / 100,
            'sources_found': min(1.0, session_result.get('sources_count', 0) / 5),
            'processing_efficiency': max(0, 1 - (session_result.get('execution_time', 60) / 120)),
            'error_rate': 1 - session_result.get('error_count', 0) * 0.2
        }
        
        # Weighted average
        weights = {'verification_confidence': 0.4, 'sources_found': 0.3, 'processing_efficiency': 0.2, 'error_rate': 0.1}
        success_score = sum(factors[key] * weights[key] for key in factors)
        
        return max(0, min(1, success_score))

    def _save_learning_state(self):
        """Save learning progress for persistence"""
        try:
            learning_state = {
                'strategy_weights': self.strategy_weights,
                'performance_history': self.performance_history[-50:],  # Keep last 50 sessions
                'last_updated': datetime.now().isoformat()
            }
            
            with open('output/learning_state.json', 'w') as f:
                json.dump(learning_state, f, indent=2)
                
        except Exception as e:
            logging.warning(f"Could not save learning state: {e}")

    def load_learning_state(self):
        """Load previous learning progress"""
        try:
            with open('output/learning_state.json', 'r') as f:
                state = json.load(f)
                self.strategy_weights = state.get('strategy_weights', self.strategy_weights)
                self.performance_history = state.get('performance_history', [])
                
        except FileNotFoundError:
            logging.info("No previous learning state found, starting fresh")
        except Exception as e:
            logging.warning(f"Could not load learning state: {e}")

    def get_performance_insights(self) -> Dict:
        """Generate insights for system improvement"""
        if len(self.performance_history) < 5:
            return {'message': 'Insufficient data for insights'}
            
        recent_sessions = self.performance_history[-10:]
        
        insights = {
            'avg_success_rate': np.mean([s['success_score'] for s in recent_sessions]),
            'avg_processing_time': np.mean([s['processing_time'] for s in recent_sessions]),
            'improvement_trend': self._calculate_improvement_trend(),
            'best_strategy': max(self.strategy_weights.items(), key=lambda x: x[1])[0],
            'recommendations': self._generate_recommendations()
        }
        
        return insights

    def _calculate_improvement_trend(self) -> str:
        """Calculate if system is improving over time"""
        if len(self.performance_history) < 6:
            return "insufficient_data"
            
        recent_avg = np.mean([s['success_score'] for s in self.performance_history[-5:]])
        older_avg = np.mean([s['success_score'] for s in self.performance_history[-10:-5]])
        
        if recent_avg > older_avg + 0.1:
            return "improving"
        elif recent_avg < older_avg - 0.1:
            return "declining"
        else:
            return "stable"

    def _generate_recommendations(self) -> List[str]:
        """Generate improvement recommendations based on performance"""
        recommendations = []
        
        if self.shared_memory['agent_performance']['source_hunter']['success_rate'] < 0.7:
            recommendations.append("Improve source hunting algorithms or expand source database")
            
        if self.shared_memory['workflow_metrics']['avg_processing_time'] > 60:
            recommendations.append("Optimize processing pipeline or implement better parallelization")
            
        if self.strategy_weights['parallel_search'] > 0.7:
            recommendations.append("Consider investing in faster parallel processing capabilities")
            
        return recommendations
        
    def create_orchestration_task(self, claim: str):
        from crewai import Task
        return Task(
            description=f"""
            Orchestrate the fact-checking of this claim: "{claim}"
            
            Your responsibilities:
            1. Delegate source hunting to find diverse, credible sources
            2. Coordinate fact verification across multiple sources
            3. Ensure bias analysis is performed on all sources
            4. Compile final verification report
            5. Handle any errors or conflicts that arise
            6. Make final determination on claim accuracy
            
            Success Criteria:
            - At least 3 credible sources analyzed
            - Bias assessment completed for each source
            - Clear verdict with confidence score
            - Detailed reasoning provided
            """,
            agent=self.agent,
            expected_output="A comprehensive fact-check report with verdict, confidence score, and detailed analysis"
        )

    def handle_error(self, error_msg: str, context: Dict):
        """Error handling and fallback mechanisms"""
        logging.error(f"Controller Agent Error: {error_msg}")
        
        fallback_strategies = {
            "source_not_found": "Search with broader terms",
            "verification_failed": "Lower confidence score and note limitations",
            "bias_analysis_error": "Proceed with manual bias assessment",
            "timeout": "Use cached results or partial analysis"
        }
        
        return fallback_strategies.get(context.get('error_type'), "Continue with available data")