import numpy as np
import json
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import logging

class ReinforcementLearningSystem:
    """
    Implements Q-learning concepts for agent performance improvement
    Critical requirement: "Apply reinforcement learning concepts to improve agent performance"
    """
    
    def __init__(self):
        # Q-learning parameters
        self.learning_rate = 0.1
        self.discount_factor = 0.9
        self.exploration_rate = 0.2
        
        # State-action-reward tracking
        self.q_table = {}  # State -> Action -> Q-value
        self.state_history = []
        self.action_history = []
        self.reward_history = []
        
        # Agent performance states
        self.performance_states = {
            'source_finding': ['few_sources', 'adequate_sources', 'many_sources'],
            'verification_accuracy': ['low_confidence', 'medium_confidence', 'high_confidence'],
            'processing_speed': ['slow', 'medium', 'fast'],
            'user_satisfaction': ['unsatisfied', 'neutral', 'satisfied']
        }
        
        # Available actions for optimization
        self.available_actions = {
            'source_strategy': ['broad_search', 'focused_search', 'fact_checker_priority'],
            'verification_approach': ['quick_verify', 'thorough_verify', 'expert_consensus'],
            'execution_mode': ['sequential', 'parallel', 'hierarchical'],
            'resource_allocation': ['balanced', 'speed_focused', 'accuracy_focused']
        }
        
        self.initialize_q_table()

    def initialize_q_table(self):
        """Initialize Q-table with default values"""
        for state_category, states in self.performance_states.items():
            for state in states:
                if state not in self.q_table:
                    self.q_table[state] = {}
                    
                for action_category, actions in self.available_actions.items():
                    for action in actions:
                        self.q_table[state][action] = 0.0  # Initialize with neutral values

    def get_current_state(self, workflow_metrics: Dict) -> str:
        """Determine current system state based on performance metrics"""
        
        # Analyze recent performance to determine state
        sources_count = workflow_metrics.get('avg_sources_found', 3)
        confidence_avg = workflow_metrics.get('avg_confidence', 70)
        processing_time = workflow_metrics.get('avg_processing_time', 45)
        satisfaction = workflow_metrics.get('user_satisfaction', 0.7)
        
        # Map metrics to states
        source_state = 'many_sources' if sources_count >= 5 else 'adequate_sources' if sources_count >= 3 else 'few_sources'
        confidence_state = 'high_confidence' if confidence_avg >= 80 else 'medium_confidence' if confidence_avg >= 60 else 'low_confidence'
        speed_state = 'fast' if processing_time <= 30 else 'medium' if processing_time <= 60 else 'slow'
        satisfaction_state = 'satisfied' if satisfaction >= 0.8 else 'neutral' if satisfaction >= 0.6 else 'unsatisfied'
        
        # Use most critical state as primary state
        critical_states = [source_state, confidence_state, speed_state, satisfaction_state]
        return self._determine_primary_state(critical_states)

    def _determine_primary_state(self, states: List[str]) -> str:
        """Determine primary state for Q-learning focus"""
        # Priority order: confidence > sources > speed > satisfaction
        state_priorities = {
            'low_confidence': 10, 'few_sources': 8, 'slow': 6, 'unsatisfied': 4,
            'medium_confidence': 5, 'adequate_sources': 3, 'medium': 2, 'neutral': 1,
            'high_confidence': 0, 'many_sources': 0, 'fast': 0, 'satisfied': 0
        }
        
        # Return state with highest priority (highest score = most critical)
        return max(states, key=lambda s: state_priorities.get(s, 0))

    def select_action(self, current_state: str) -> Dict[str, str]:
        """Select actions using epsilon-greedy strategy"""
        
        actions_to_take = {}
        
        for action_category, actions in self.available_actions.items():
            if np.random.random() < self.exploration_rate:
                # Explore: random action
                action = np.random.choice(actions)
            else:
                # Exploit: best known action
                action_values = {action: self.q_table.get(current_state, {}).get(action, 0.0) 
                               for action in actions}
                action = max(action_values.items(), key=lambda x: x[1])[0]
            
            actions_to_take[action_category] = action
        
        return actions_to_take

    def calculate_reward(self, session_result: Dict) -> float:
        """
        Calculate reward based on session performance
        Reward function considers multiple objectives
        """
        # Base performance metrics
        confidence_score = session_result.get('confidence_score', 50) / 100.0
        processing_time = session_result.get('execution_time', 60)
        sources_found = session_result.get('sources_count', 3)
        error_count = session_result.get('error_count', 0)
        
        # Reward components
        accuracy_reward = confidence_score * 0.4  # 40% weight on accuracy
        efficiency_reward = max(0, (90 - processing_time) / 90) * 0.3  # 30% weight on speed
        completeness_reward = min(1.0, sources_found / 5) * 0.2  # 20% weight on thoroughness
        reliability_reward = max(0, (1 - error_count * 0.2)) * 0.1  # 10% weight on reliability
        
        total_reward = accuracy_reward + efficiency_reward + completeness_reward + reliability_reward
        
        # Bonus for exceptional performance
        if confidence_score > 0.9 and processing_time < 30:
            total_reward += 0.1  # Bonus for excellent performance
        
        # Penalty for poor performance
        if confidence_score < 0.5 or error_count > 2:
            total_reward -= 0.2  # Penalty for poor performance
        
        return max(-1.0, min(1.0, total_reward))  # Clamp between -1 and 1

    def update_q_values(self, state: str, actions: Dict[str, str], reward: float, next_state: str):
        """Update Q-values using Q-learning algorithm"""
        
        for action_category, action in actions.items():
            if state not in self.q_table:
                self.q_table[state] = {}
            if action not in self.q_table[state]:
                self.q_table[state][action] = 0.0
            
            # Find max Q-value for next state
            next_state_max_q = 0.0
            if next_state in self.q_table:
                next_state_actions = [act for act_cat, acts in self.available_actions.items() 
                                    for act in acts if act in self.q_table[next_state]]
                if next_state_actions:
                    next_state_max_q = max(self.q_table[next_state][act] for act in next_state_actions)
            
            # Q-learning update rule
            current_q = self.q_table[state][action]
            new_q = current_q + self.learning_rate * (reward + self.discount_factor * next_state_max_q - current_q)
            self.q_table[state][action] = new_q

    def learn_from_session(self, session_data: Dict):
        """Main learning function called after each fact-checking session"""
        
        # Determine states
        current_metrics = self._extract_metrics_from_session(session_data)
        current_state = self.get_current_state(current_metrics)
        
        # Get actions taken (inferred from session data)
        actions_taken = self._infer_actions_from_session(session_data)
        
        # Calculate reward
        reward = self.calculate_reward(session_data)
        
        # Determine next state (for future planning)
        next_state = self._predict_next_state(current_state, reward)
        
        # Update Q-values
        self.update_q_values(current_state, actions_taken, reward, next_state)
        
        # Track learning progress
        self.state_history.append(current_state)
        self.action_history.append(actions_taken)
        self.reward_history.append(reward)
        
        # Decay exploration rate over time (more exploitation as we learn)
        self.exploration_rate = max(0.05, self.exploration_rate * 0.995)
        
        logging.info(f"RL Update: State={current_state}, Reward={reward:.3f}, Exploration={self.exploration_rate:.3f}")

    def _extract_metrics_from_session(self, session_data: Dict) -> Dict:
        """Extract relevant metrics from session for state determination"""
        return {
            'avg_sources_found': session_data.get('sources_count', 3),
            'avg_confidence': session_data.get('confidence_score', 70),
            'avg_processing_time': session_data.get('execution_time', 45),
            'user_satisfaction': session_data.get('user_satisfaction', 0.7)
        }

    def _infer_actions_from_session(self, session_data: Dict) -> Dict[str, str]:
        """Infer what actions were taken during the session"""
        return {
            'source_strategy': session_data.get('source_strategy', 'broad_search'),
            'verification_approach': session_data.get('verification_approach', 'thorough_verify'),
            'execution_mode': session_data.get('execution_mode', 'sequential'),
            'resource_allocation': session_data.get('resource_allocation', 'balanced')
        }

    def _predict_next_state(self, current_state: str, reward: float) -> str:
        """Predict likely next state based on current performance"""
        if reward > 0.5:
            # Good performance, likely to improve or maintain
            state_transitions = {
                'few_sources': 'adequate_sources',
                'low_confidence': 'medium_confidence',
                'slow': 'medium',
                'unsatisfied': 'neutral'
            }
            return state_transitions.get(current_state, current_state)
        elif reward < -0.2:
            # Poor performance, likely to degrade
            state_transitions = {
                'high_confidence': 'medium_confidence',
                'many_sources': 'adequate_sources',
                'fast': 'medium',
                'satisfied': 'neutral'
            }
            return state_transitions.get(current_state, current_state)
        else:
            # Stable performance
            return current_state

    def get_optimal_strategy(self, current_metrics: Dict) -> Dict[str, str]:
        """Get optimal strategy based on learned Q-values"""
        current_state = self.get_current_state(current_metrics)
        
        optimal_actions = {}
        
        for action_category, actions in self.available_actions.items():
            if current_state in self.q_table:
                action_values = {action: self.q_table[current_state].get(action, 0.0) 
                               for action in actions}
                optimal_action = max(action_values.items(), key=lambda x: x[1])[0]
            else:
                optimal_action = actions[0]  # Default to first action if no learning data
            
            optimal_actions[action_category] = optimal_action
        
        return optimal_actions

    def get_learning_analytics(self) -> Dict:
        """Generate analytics about learning progress"""
        if len(self.reward_history) < 5:
            return {'status': 'insufficient_data'}
        
        recent_rewards = self.reward_history[-10:]
        older_rewards = self.reward_history[-20:-10] if len(self.reward_history) >= 20 else self.reward_history[:-10]
        
        analytics = {
            'total_sessions': len(self.reward_history),
            'average_reward': np.mean(self.reward_history),
            'recent_average_reward': np.mean(recent_rewards),
            'reward_trend': 'improving' if np.mean(recent_rewards) > np.mean(older_rewards) else 'stable_or_declining',
            'exploration_rate': self.exploration_rate,
            'q_table_size': len(self.q_table),
            'most_visited_states': self._get_most_visited_states(),
            'best_actions_learned': self._get_best_actions()
        }
        
        return analytics

    def _get_most_visited_states(self) -> List[Tuple[str, int]]:
        """Get most frequently visited states"""
        from collections import Counter
        state_counts = Counter(self.state_history)
        return state_counts.most_common(5)

    def _get_best_actions(self) -> Dict[str, str]:
        """Get best learned actions across all states"""
        best_actions = {}
        
        for action_category in self.available_actions:
            action_scores = {}
            
            for state, actions in self.q_table.items():
                for action, q_value in actions.items():
                    if any(action in acts for acts in self.available_actions[action_category]):
                        if action not in action_scores:
                            action_scores[action] = []
                        action_scores[action].append(q_value)
            
            # Find action with highest average Q-value
            if action_scores:
                avg_scores = {action: np.mean(q_values) for action, q_values in action_scores.items()}
                best_action = max(avg_scores.items(), key=lambda x: x[1])[0]
                best_actions[action_category] = best_action
        
        return best_actions

    def save_learning_state(self, filepath: str = 'output/rl_state.json'):
        """Save reinforcement learning state for persistence"""
        learning_state = {
            'q_table': self.q_table,
            'learning_rate': self.learning_rate,
            'discount_factor': self.discount_factor,
            'exploration_rate': self.exploration_rate,
            'state_history': self.state_history[-100:],  # Keep last 100 states
            'reward_history': self.reward_history[-100:],  # Keep last 100 rewards
            'timestamp': datetime.now().isoformat(),
            'learning_analytics': self.get_learning_analytics()
        }
        
        try:
            with open(filepath, 'w') as f:
                json.dump(learning_state, f, indent=2)
            logging.info(f"Reinforcement learning state saved to {filepath}")
        except Exception as e:
            logging.error(f"Failed to save RL state: {e}")

    def load_learning_state(self, filepath: str = 'output/rl_state.json'):
        """Load previous reinforcement learning state"""
        try:
            with open(filepath, 'r') as f:
                learning_state = json.load(f)
            
            self.q_table = learning_state.get('q_table', {})
            self.learning_rate = learning_state.get('learning_rate', 0.1)
            self.exploration_rate = learning_state.get('exploration_rate', 0.2)
            self.state_history = learning_state.get('state_history', [])
            self.reward_history = learning_state.get('reward_history', [])
            
            logging.info(f"Reinforcement learning state loaded from {filepath}")
            
        except FileNotFoundError:
            logging.info("No previous RL state found, starting fresh")
        except Exception as e:
            logging.error(f"Failed to load RL state: {e}")

# Integration with Controller Agent
class EnhancedControllerAgent:
    """Enhanced controller that integrates reinforcement learning"""
    
    def __init__(self):
        # ... (previous controller code) ...
        self.rl_system = ReinforcementLearningSystem()
        self.rl_system.load_learning_state()
        
    def make_rl_optimized_decision(self, claim: str, current_metrics: Dict) -> Dict:
        """Make orchestration decisions optimized by reinforcement learning"""
        
        # Get optimal strategy from RL system
        optimal_actions = self.rl_system.get_optimal_strategy(current_metrics)
        
        # Apply learned optimizations to orchestration plan
        orchestration_plan = {
            'strategy': 'rl_optimized',
            'execution_mode': optimal_actions.get('execution_mode', 'sequential'),
            'source_strategy': optimal_actions.get('source_strategy', 'broad_search'),
            'verification_approach': optimal_actions.get('verification_approach', 'thorough_verify'),
            'resource_allocation': optimal_actions.get('resource_allocation', 'balanced'),
            'confidence_threshold': 0.7,
            'learning_guided': True
        }
        
        # Adjust agent allocation based on learned preferences
        if orchestration_plan['resource_allocation'] == 'speed_focused':
            orchestration_plan['agent_allocation'] = {
                'source_hunter': {'priority': 'high', 'max_sources': 3, 'timeout': 20},
                'fact_verifier': {'priority': 'medium', 'cross_reference_threshold': 2},
                'bias_analyzer': {'priority': 'low', 'deep_analysis': False}
            }
        elif orchestration_plan['resource_allocation'] == 'accuracy_focused':
            orchestration_plan['agent_allocation'] = {
                'source_hunter': {'priority': 'high', 'max_sources': 7, 'timeout': 45},
                'fact_verifier': {'priority': 'high', 'cross_reference_threshold': 4},
                'bias_analyzer': {'priority': 'high', 'deep_analysis': True}
            }
        else:  # balanced
            orchestration_plan['agent_allocation'] = {
                'source_hunter': {'priority': 'medium', 'max_sources': 5, 'timeout': 30},
                'fact_verifier': {'priority': 'high', 'cross_reference_threshold': 3},
                'bias_analyzer': {'priority': 'medium', 'deep_analysis': True}
            }
        
        return orchestration_plan

    def process_rl_feedback(self, session_result: Dict):
        """Process session results for reinforcement learning"""
        
        # Learn from the session
        self.rl_system.learn_from_session(session_result)
        
        # Update performance metrics
        self.update_performance_metrics(session_result)
        
        # Save learning progress periodically
        if len(self.rl_system.reward_history) % 5 == 0:  # Every 5 sessions
            self.rl_system.save_learning_state()
            
        # Log learning progress
        analytics = self.rl_system.get_learning_analytics()
        logging.info(f"RL Analytics: Avg Reward={analytics.get('average_reward', 0):.3f}, "
                    f"Trend={analytics.get('reward_trend', 'unknown')}")