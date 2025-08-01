from crewai import Crew, Task, Process
from agents.controller_agent import ControllerAgent
from agents.source_hunter import SourceHunterAgent
from agents.fact_verifier import FactVerifierAgent
from agents.bias_analyzer import BiasAnalyzerAgent
from tools.web_search import web_search_tool, fetch_article_content
from tools.text_processor import text_analysis_tool, content_summarizer
from tools.output_formatter import report_formatter, json_exporter
from tools.bias_detector import bias_detection_tool, source_credibility_checker
import logging
import time
import asyncio
import concurrent.futures
from typing import Dict, List
import threading

class FactCheckWorkflow:
    def __init__(self):
        # Initialize agents
        self.controller = ControllerAgent()
        self.source_hunter = SourceHunterAgent()
        self.fact_verifier = FactVerifierAgent()
        self.bias_analyzer = BiasAnalyzerAgent()
        
        # Load previous learning state
        self.controller.load_learning_state()
        
        # Available tools
        self.tools = [
            web_search_tool,
            fetch_article_content,
            text_analysis_tool,
            content_summarizer,
            bias_detection_tool,
            source_credibility_checker,
            report_formatter,
            json_exporter
        ]
        
        # Workflow execution modes
        self.execution_modes = ['sequential', 'parallel', 'hierarchical']
        self.setup_logging()
        self.setup_feedback_system()

    def setup_feedback_system(self):
        """Setup feedback loops for agent improvement"""
        self.feedback_metrics = {
            'agent_performance': {},
            'tool_effectiveness': {},
            'workflow_efficiency': {},
            'user_satisfaction': []
        }

    def fact_check_claim(self, claim: str, execution_mode: str = 'adaptive') -> Dict:
        """
        Main workflow to fact-check a news claim with multiple execution strategies
        """
        logging.info(f"Starting fact-check for claim: {claim}")
        start_time = time.time()
        
        try:
            # Controller makes strategic decisions
            claim_complexity = self.controller._analyze_claim_complexity(claim)
            orchestration_plan = self.controller.make_orchestration_decision(
                claim, claim_complexity['complexity_score']
            )
            
            # Choose execution mode based on complexity and learning
            if execution_mode == 'adaptive':
                if claim_complexity['complexity_score'] > 0.7:
                    execution_mode = 'hierarchical'
                elif claim_complexity['requires_recent_data']:
                    execution_mode = 'parallel'
                else:
                    execution_mode = 'sequential'
            
            logging.info(f"Using {execution_mode} execution mode with {orchestration_plan['strategy']} strategy")
            
            # Execute based on chosen mode
            if execution_mode == 'parallel':
                result = self._execute_parallel_workflow(claim, orchestration_plan)
            elif execution_mode == 'hierarchical':
                result = self._execute_hierarchical_workflow(claim, orchestration_plan)
            else:
                result = self._execute_sequential_workflow(claim, orchestration_plan)
            
            execution_time = time.time() - start_time
            
            # Update shared memory and learning
            session_data = {
                'claim': claim,
                'execution_time': execution_time,
                'strategy': orchestration_plan['strategy'],
                'execution_mode': execution_mode,
                'sources_count': result.get('sources_analyzed', 0),
                'confidence_score': result.get('confidence_score', 0),
                'error_count': result.get('errors', 0)
            }
            
            self.controller.shared_memory['current_session'] = session_data
            self.controller.update_performance_metrics(session_data)
            self._update_feedback_metrics(session_data, result)
            
            logging.info(f"Fact-check completed in {execution_time:.2f} seconds")
            
            return {
                'claim': claim,
                'result': result,
                'execution_time': execution_time,
                'execution_mode': execution_mode,
                'strategy': orchestration_plan['strategy'],
                'timestamp': time.time(),
                'performance_insights': self.controller.get_performance_insights()
            }
            
        except Exception as e:
            logging.error(f"Workflow error: {e}")
            error_result = {
                'claim': claim,
                'error': str(e),
                'execution_time': time.time() - start_time,
                'timestamp': time.time()
            }
            self.controller.update_performance_metrics(error_result)
            return error_result

    def _execute_sequential_workflow(self, claim: str, plan: Dict) -> Dict:
        """Traditional sequential execution"""
        
        # Step 1: Search for sources
        search_task = Task(
            description=f"""
            Search for credible news sources about: "{claim}"
            
            Requirements based on orchestration plan:
            - Find {plan['agent_allocation']['source_hunter']['max_sources']} sources
            - Priority level: {plan['agent_allocation']['source_hunter']['priority']}
            - Focus on credible mainstream outlets
            - Include fact-checking websites if available
            
            Use web_search_tool and fetch_article_content tools.
            Update shared memory with findings.
            """,
            agent=self.source_hunter.agent,
            tools=[web_search_tool, fetch_article_content, source_credibility_checker],
            expected_output="List of sources with content, URLs, and credibility assessments"
        )

        # Step 2: Verify facts
        verification_task = Task(
            description=f"""
            Cross-reference and verify: "{claim}"
            
            Requirements:
            - Cross-reference threshold: {plan['agent_allocation']['fact_verifier']['cross_reference_threshold']} sources minimum
            - Confidence threshold: {plan['confidence_threshold']}
            - Use findings from source hunter in shared memory
            
            Provide feedback on source hunter performance.
            """,
            agent=self.fact_verifier.agent,
            tools=[text_analysis_tool, content_summarizer],
            expected_output="Verification report with accuracy rating and confidence score",
            context=[search_task]
        )

        # Step 3: Analyze bias
        bias_task = Task(
            description=f"""
            Analyze bias patterns for: "{claim}"
            
            Deep analysis: {plan['agent_allocation']['bias_analyzer']['deep_analysis']}
            
            Provide feedback on previous agents' source selection and verification quality.
            """,
            agent=self.bias_analyzer.agent,
            tools=[bias_detection_tool, text_analysis_tool],
            expected_output="Bias analysis with feedback on source quality",
            context=[search_task, verification_task]
        )

        # Step 4: Generate report with feedback integration
        final_task = Task(
            description=f"""
            Generate comprehensive fact-check report incorporating all feedback.
            Include performance metrics and improvement suggestions.
            """,
            agent=self.controller.agent,
            tools=[report_formatter, json_exporter],
            expected_output="Final report with performance feedback",
            context=[search_task, verification_task, bias_task]
        )

        # Create crew with sequential process
        crew = Crew(
            agents=[self.source_hunter.agent, self.fact_verifier.agent, 
                   self.bias_analyzer.agent, self.controller.agent],
            tasks=[search_task, verification_task, bias_task, final_task],
            process=Process.sequential,
            memory=True,
            verbose=True
        )

        return crew.kickoff()

    def _execute_parallel_workflow(self, claim: str, plan: Dict) -> Dict:
        """Parallel execution for time-sensitive claims"""
        
        # Parallel Phase 1: Simultaneous source hunting and initial analysis
        search_task = Task(
            description=f"Search for sources about: '{claim}' - Priority: HIGH",
            agent=self.source_hunter.agent,
            tools=[web_search_tool, fetch_article_content],
            expected_output="Source list with initial credibility assessment"
        )
        
        preliminary_analysis_task = Task(
            description=f"Perform preliminary analysis of claim structure: '{claim}'",
            agent=self.fact_verifier.agent,
            tools=[text_analysis_tool],
            expected_output="Initial claim analysis and verification strategy"
        )
        
        # Parallel Phase 2: Content analysis and bias detection
        content_verification_task = Task(
            description=f"Deep content verification using found sources",
            agent=self.fact_verifier.agent,
            tools=[text_analysis_tool, content_summarizer],
            expected_output="Detailed verification results",
            context=[search_task]
        )
        
        bias_analysis_task = Task(
            description=f"Comprehensive bias analysis of all sources",
            agent=self.bias_analyzer.agent,
            tools=[bias_detection_tool],
            expected_output="Bias patterns and source reliability assessment",
            context=[search_task]
        )
        
        # Final coordination task
        coordination_task = Task(
            description=f"Coordinate parallel results and generate final report",
            agent=self.controller.agent,
            tools=[report_formatter, json_exporter],
            expected_output="Integrated final report",
            context=[content_verification_task, bias_analysis_task]
        )

        # Create crew with parallel-capable process
        crew = Crew(
            agents=[self.source_hunter.agent, self.fact_verifier.agent, 
                   self.bias_analyzer.agent, self.controller.agent],
            tasks=[search_task, preliminary_analysis_task, content_verification_task, 
                   bias_analysis_task, coordination_task],
            process=Process.sequential,  # CrewAI handles internal parallelization
            memory=True,
            verbose=True,
            manager_llm="gpt-3.5-turbo"  # Optional: specify LLM for coordination
        )

        return crew.kickoff()

    def _execute_hierarchical_workflow(self, claim: str, plan: Dict) -> Dict:
        """Hierarchical execution with manager-worker pattern"""
        
        # Manager-level task (Controller oversees everything)
        manager_task = Task(
            description=f"""
            As the manager, oversee the complete fact-checking of: "{claim}"
            
            Delegate tasks hierarchically:
            1. Direct source hunter to find diverse sources
            2. Direct fact verifier to cross-reference findings  
            3. Direct bias analyzer to assess source reliability
            4. Integrate all findings into final determination
            
            Make executive decisions on:
            - Resource allocation between agents
            - Quality thresholds for each phase
            - Final verdict and confidence assessment
            
            Maintain oversight of agent performance and provide feedback.
            """,
            agent=self.controller.agent,
            tools=self.tools,
            expected_output="Executive summary with hierarchical oversight results"
        )
        
        # Worker-level tasks (Specialized agents report to controller)
        source_task = Task(
            description=f"""
            Report to Controller: Find and evaluate sources for "{claim}"
            
            Provide regular updates on:
            - Search progress and challenges
            - Source quality and diversity
            - Recommendations for verification approach
            """,
            agent=self.source_hunter.agent,
            tools=[web_search_tool, fetch_article_content, source_credibility_checker],
            expected_output="Source report with recommendations for next steps"
        )
        
        verification_task = Task(
            description=f"""
            Report to Controller: Verify "{claim}" using provided sources
            
            Escalate to controller if:
            - Conflicting information found
            - Insufficient sources available
            - Confidence below threshold
            """,
            agent=self.fact_verifier.agent,
            tools=[text_analysis_tool, content_summarizer],
            expected_output="Verification findings with escalation notes",
            context=[source_task]
        )
        
        bias_task = Task(
            description=f"""
            Report to Controller: Analyze bias in sources for "{claim}"
            
            Provide recommendations on:
            - Source reliability for final verdict
            - Potential bias impact on verification
            - Additional sources needed if bias detected
            """,
            agent=self.bias_analyzer.agent,
            tools=[bias_detection_tool, text_analysis_tool],
            expected_output="Bias assessment with reliability recommendations",
            context=[source_task, verification_task]
        )

        # Create hierarchical crew
        crew = Crew(
            agents=[self.controller.agent, self.source_hunter.agent, 
                   self.fact_verifier.agent, self.bias_analyzer.agent],
            tasks=[manager_task, source_task, verification_task, bias_task],
            process=Process.hierarchical,
            manager_llm="gpt-4",  # More capable model for manager role
            memory=True,
            verbose=True
        )

        return crew.kickoff()

    def _update_feedback_metrics(self, session_data: Dict, result: Dict):
        """Update feedback metrics for continuous improvement"""
        
        # Agent performance feedback
        agents_performance = {
            'source_hunter': {
                'sources_found': session_data.get('sources_count', 0),
                'avg_credibility': result.get('avg_source_credibility', 0),
                'processing_time': session_data.get('source_hunting_time', 0)
            },
            'fact_verifier': {
                'verification_confidence': result.get('confidence_score', 0),
                'cross_references': result.get('cross_references_made', 0),
                'processing_time': session_data.get('verification_time', 0)
            },
            'bias_analyzer': {
                'bias_patterns_detected': result.get('bias_patterns_count', 0),
                'analysis_depth': result.get('bias_analysis_depth', 0),
                'processing_time': session_data.get('bias_analysis_time', 0)
            }
        }
        
        # Update agent performance in controller's shared memory
        for agent, metrics in agents_performance.items():
            if agent in self.controller.shared_memory['agent_performance']:
                # Running average update
                current = self.controller.shared_memory['agent_performance'][agent]
                for metric, value in metrics.items():
                    if metric in current:
                        current[metric] = (current[metric] * 0.9) + (value * 0.1)
                    else:
                        current[metric] = value

    def setup_continuous_learning(self):
        """Setup continuous learning and adaptation"""
        self.learning_thread = threading.Thread(
            target=self._background_learning_process,
            daemon=True
        )
        self.learning_thread.start()

    def _background_learning_process(self):
        """Background process for continuous learning"""
        while True:
            try:
                time.sleep(300)  # Run every 5 minutes
                
                # Analyze recent performance
                insights = self.controller.get_performance_insights()
                
                # Auto-adjust strategy weights based on performance
                if insights.get('improvement_trend') == 'declining':
                    logging.info("Performance declining, adjusting strategy weights")
                    self._auto_adjust_strategies()
                    
                # Save learning state periodically
                self.controller._save_learning_state()
                
            except Exception as e:
                logging.error(f"Background learning error: {e}")

    def _auto_adjust_strategies(self):
        """Automatically adjust strategies based on performance"""
        performance_data = self.controller.performance_history[-10:] if len(self.controller.performance_history) >= 10 else self.controller.performance_history
        
        if not performance_data:
            return
            
        # Find best performing strategy
        strategy_performance = {}
        for session in performance_data:
            strategy = session.get('strategy', 'unknown')
            if strategy not in strategy_performance:
                strategy_performance[strategy] = []
            strategy_performance[strategy].append(session['success_score'])
        
        # Boost weight of best performing strategy
        best_strategy = max(strategy_performance.items(), 
                          key=lambda x: sum(x[1])/len(x[1]) if x[1] else 0)
        
        if best_strategy[0] in self.controller.strategy_weights:
            self.controller.strategy_weights[best_strategy[0]] += 0.1
            
        # Normalize weights
        total = sum(self.controller.strategy_weights.values())
        for key in self.controller.strategy_weights:
            self.controller.strategy_weights[key] /= total

    def get_system_performance_report(self) -> Dict:
        """Generate comprehensive system performance report"""
        insights = self.controller.get_performance_insights()
        
        report = {
            'system_metrics': {
                'total_claims_processed': len(self.controller.performance_history),
                'average_success_rate': insights.get('avg_success_rate', 0),
                'average_processing_time': insights.get('avg_processing_time', 0),
                'improvement_trend': insights.get('improvement_trend', 'unknown')
            },
            'agent_performance': self.controller.shared_memory['agent_performance'],
            'current_strategy_weights': self.controller.strategy_weights,
            'recommendations': insights.get('recommendations', []),
            'feedback_metrics': self.feedback_metrics
        }
        
        return report

    def batch_fact_check(self, claims: List[str]) -> List[Dict]:
        """Process multiple claims with adaptive learning"""
        results = []
        
        for i, claim in enumerate(claims):
            logging.info(f"Processing batch claim {i+1}/{len(claims)}")
            
            # Adaptive execution mode based on learning
            execution_mode = 'adaptive'
            if i > 2:  # After processing a few claims, use learned preferences
                best_mode = self._determine_best_execution_mode()
                execution_mode = best_mode
            
            result = self.fact_check_claim(claim, execution_mode)
            results.append(result)
            
            # Brief pause for rate limiting and learning integration
            time.sleep(2)
            
        return results

    def _determine_best_execution_mode(self) -> str:
        """Determine best execution mode based on recent performance"""
        recent_sessions = self.controller.performance_history[-5:]
        
        if not recent_sessions:
            return 'sequential'
            
        mode_performance = {}
        for session in recent_sessions:
            mode = session.get('execution_mode', 'sequential')
            if mode not in mode_performance:
                mode_performance[mode] = []
            mode_performance[mode].append(session['success_score'])
        
        # Return mode with highest average success
        best_mode = max(mode_performance.items(),
                       key=lambda x: sum(x[1])/len(x[1]) if x[1] else 0)
        
        return best_mode[0] if best_mode[1] else 'sequential'

    def setup_logging(self):
        """Setup comprehensive logging for workflow tracking"""
        import os
        os.makedirs('logs', exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(name)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/fact_check.log'),
                logging.FileHandler('logs/performance.log'),
                logging.StreamHandler()
            ]
        )
        
        # Create separate loggers for different components
        self.performance_logger = logging.getLogger('performance')
        self.workflow_logger = logging.getLogger('workflow')
        self.learning_logger = logging.getLogger('learning')