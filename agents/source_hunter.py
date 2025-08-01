from crewai import Agent, Task
from typing import List, Dict
import json
import time

class SourceHunterAgent:
    def __init__(self):
        self.agent = Agent(
            role='Source Hunter',
            goal='Find diverse, credible news sources for comprehensive fact-checking',
            backstory="""You are a skilled research librarian and digital investigator with expertise in 
                        identifying credible news sources. You know how to find information from multiple 
                        perspectives and can distinguish between reliable and unreliable sources. You excel 
                        at using various search strategies to uncover comprehensive coverage of any topic.
                        You learn from each search to improve future source discovery.""",
            memory=True,
            verbose=True,
            max_iter=3,
            step_callback=self.step_callback
        )
        
        # Enhanced memory system
        self.search_memory = {
            'successful_queries': [],
            'source_quality_history': {},
            'domain_reliability': {},
            'search_strategies': {
                'broad_first': 0.7,
                'specific_first': 0.3,
                'fact_checker_priority': 0.8
            }
        }
        
        # Communication protocol
        self.communication_log = []
        
    def step_callback(self, step):
        """Callback for memory updates and communication"""
        self.communication_log.append({
            'timestamp': time.time(),
            'step': step.action,
            'observation': step.observation,
            'agent_thoughts': step.thought
        })
        
        # Update memory based on step results
        self._update_search_memory(step)

    def _update_search_memory(self, step):
        """Update search memory based on step results"""
        if 'search' in step.action.lower():
            query_success = 'error' not in step.observation.lower()
            
            if query_success:
                self.search_memory['successful_queries'].append({
                    'query': step.action,
                    'timestamp': time.time(),
                    'success_score': 1.0
                })
                
        # Keep only recent successful queries (last 50)
        self.search_memory['successful_queries'] = self.search_memory['successful_queries'][-50:]

    def create_adaptive_search_task(self, claim: str, orchestration_plan: Dict):
        """Create search task that adapts based on memory and orchestration plan"""
        
        # Adapt search strategy based on memory
        max_sources = orchestration_plan['agent_allocation']['source_hunter']['max_sources']
        priority = orchestration_plan['agent_allocation']['source_hunter']['priority']
        
        # Use memory to optimize search approach
        if self.search_memory['search_strategies']['fact_checker_priority'] > 0.6:
            search_priority = "Prioritize fact-checking websites first, then mainstream news"
        else:
            search_priority = "Prioritize mainstream news outlets first"
            
        return Task(
            description=f"""
            Find credible news sources for: "{claim}"
            
            ADAPTIVE SEARCH STRATEGY (based on learned patterns):
            {search_priority}
            
            Requirements:
            - Target: {max_sources} sources (Priority: {priority})
            - Use successful query patterns from memory: {[q['query'][:30] for q in self.search_memory['successful_queries'][-3:]]}
            - Avoid domains with poor reliability scores
            - Focus on diverse perspectives and recent coverage
            
            COMMUNICATION PROTOCOL:
            - Report progress after each major search iteration
            - Escalate to controller if insufficient sources found
            - Share source quality insights with fact verifier
            - Update shared memory with domain reliability scores
            
            SUCCESS CRITERIA:
            - Source diversity score > 0.7
            - Average credibility score > 70
            - At least one fact-checking source if available
            """,
            agent=self.agent,
            expected_output="Sources with metadata, quality scores, and strategic recommendations for verification team"
        )

    def communicate_with_fact_verifier(self, sources_data: List[Dict]) -> Dict:
        """Communication protocol with fact verifier agent"""
        communication = {
            'timestamp': time.time(),
            'from_agent': 'source_hunter',
            'to_agent': 'fact_verifier',
            'message_type': 'source_handoff',
            'data': {
                'sources_found': len(sources_data),
                'avg_credibility': sum(s.get('credibility_score', 0) for s in sources_data) / len(sources_data) if sources_data else 0,
                'diversity_score': self._calculate_source_diversity(sources_data),
                'recommended_verification_approach': self._recommend_verification_strategy(sources_data),
                'potential_challenges': self._identify_verification_challenges(sources_data)
            }
        }
        
        self.communication_log.append(communication)
        return communication

    def _calculate_source_diversity(self, sources: List[Dict]) -> float:
        """Calculate diversity score of found sources"""
        if not sources:
            return 0.0
            
        # Check domain diversity
        domains = set(s.get('domain', '') for s in sources)
        domain_diversity = len(domains) / len(sources)
        
        # Check credibility tier diversity
        tiers = set(s.get('credibility_tier', '') for s in sources)
        tier_diversity = len(tiers) / max(len(sources), 3)  # Normalize to max 3 tiers
        
        return (domain_diversity + tier_diversity) / 2

    def _recommend_verification_strategy(self, sources: List[Dict]) -> str:
        """Recommend verification strategy based on found sources"""
        if not sources:
            return "insufficient_sources"
            
        high_credibility_count = sum(1 for s in sources if s.get('credibility_score', 0) > 80)
        fact_checker_count = sum(1 for s in sources if 'fact' in s.get('domain', '').lower())
        
        if fact_checker_count > 0:
            return "fact_checker_priority"
        elif high_credibility_count >= 2:
            return "cross_reference_high_credibility"
        else:
            return "comprehensive_analysis_needed"

    def _identify_verification_challenges(self, sources: List[Dict]) -> List[str]:
        """Identify potential challenges for verification team"""
        challenges = []
        
        if len(sources) < 3:
            challenges.append("insufficient_source_count")
            
        avg_credibility = sum(s.get('credibility_score', 0) for s in sources) / len(sources) if sources else 0
        if avg_credibility < 60:
            challenges.append("low_average_credibility")
            
        domains = [s.get('domain', '') for s in sources]
        if len(set(domains)) < len(sources) * 0.7:
            challenges.append("limited_source_diversity")
            
        return challenges

    def assess_source_credibility(self, domain: str) -> str:
        """Enhanced credibility assessment with memory integration"""
        # Use memory of past domain performance
        if domain in self.search_memory['domain_reliability']:
            historical_score = self.search_memory['domain_reliability'][domain]
            # Blend historical with base assessment
            base_score = self._get_base_credibility_score(domain)
            final_score = (base_score * 0.6) + (historical_score * 0.4)
        else:
            final_score = self._get_base_credibility_score(domain)
            
        # Update memory
        self.search_memory['domain_reliability'][domain] = final_score
        
        if final_score >= 85:
            return "High"
        elif final_score >= 65:
            return "Medium"
        else:
            return "Low"

    def _get_base_credibility_score(self, domain: str) -> float:
        """Get base credibility score for domain"""
        high_credibility = [
            'reuters.com', 'ap.org', 'bbc.com', 'npr.org', 'pbs.org',
            'wsj.com', 'nytimes.com', 'washingtonpost.com', 'politico.com',
            'snopes.com', 'factcheck.org', 'politifact.com'
        ]
        
        medium_credibility = [
            'cnn.com', 'foxnews.com', 'msnbc.com', 'abcnews.go.com',
            'cbsnews.com', 'nbcnews.com', 'usatoday.com', 'time.com'
        ]
        
        if any(domain.endswith(site) for site in high_credibility):
            return 90.0
        elif any(domain.endswith(site) for site in medium_credibility):
            return 70.0
        else:
            return 50.0