"""
Fact Check Workflow - orchestrates multi-agent fact-checking
"""
import time
import json
from datetime import datetime
from typing import Dict, List
from agents.controller_agent import ControllerAgent
from agents.source_hunter import SourceHunterAgent
from agents.fact_verifier import FactVerifierAgent
from agents.bias_analyzer import BiasAnalyzerAgent
import config

class FactCheckWorkflow:
    def __init__(self):
        # Initialize agents
        self.controller = ControllerAgent()
        self.source_hunter = SourceHunterAgent()
        self.fact_verifier = FactVerifierAgent()
        self.bias_analyzer = BiasAnalyzerAgent()
        
        # Load previous learning state
        self.controller.load_learning_state()
        
        self.setup_logging()

    def setup_logging(self):
        """Setup logging for the workflow"""
        import logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/fact_check.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def fact_check_claim(self, claim: str, execution_mode: str = 'adaptive') -> Dict:
        """
        Main fact-checking workflow - free version
        """
        start_time = time.time()
        self.logger.info(f"Starting fact-check for claim: {claim}")
        
        try:
            # Get orchestration decision from controller
            complexity_score = self.controller._calculate_complexity_score(claim)
            orchestration_plan = self.controller.make_orchestration_decision(claim, complexity_score)
            
            # Execute based on chosen mode
            if execution_mode == 'adaptive':
                # Let controller choose best approach
                execution_mode = self._choose_execution_mode(claim, orchestration_plan)
            
            # Execute the workflow
            if execution_mode == 'parallel':
                result = self._execute_parallel(claim, orchestration_plan)
            elif execution_mode == 'hierarchical':
                result = self._execute_hierarchical(claim, orchestration_plan)
            else:  # sequential
                result = self._execute_sequential(claim, orchestration_plan)
            
            execution_time = time.time() - start_time
            
            # Compile final result
            final_result = {
                'claim': claim,
                'execution_mode': execution_mode,
                'strategy': orchestration_plan['strategy'],
                'execution_time': execution_time,
                'result': self._compile_final_report(result),
                'performance_insights': self.controller.get_performance_insights(),
                'timestamp': datetime.now().isoformat()
            }
            
            # Record performance for learning
            performance_metrics = {
                'success': True,
                'strategy': orchestration_plan['strategy'],
                'execution_time': execution_time,
                'claim_complexity': complexity_score
            }
            self.controller.record_performance(performance_metrics)
            
            # Save learning state
            self.controller.save_learning_state()
            
            return final_result
            
        except Exception as e:
            self.logger.error(f"Error in fact-checking: {str(e)}")
            return {
                'claim': claim,
                'execution_mode': execution_mode,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }

    def _choose_execution_mode(self, claim: str, orchestration_plan: Dict) -> str:
        """Choose best execution mode based on claim characteristics"""
        strategy = orchestration_plan['strategy']
        
        if strategy == 'parallel_intensive':
            return 'parallel'
        elif strategy == 'quick_verification':
            return 'sequential'
        else:
            return 'hierarchical'

    def _execute_sequential(self, claim: str, plan: Dict) -> Dict:
        """Execute workflow sequentially"""
        self.logger.info("Executing sequential workflow")
        
        # Step 1: Source hunting
        source_result = self.source_hunter.execute_task(claim, plan['agent_allocation']['source_hunter']['max_sources'])
        
        # Step 2: Fact verification
        fact_result = self.fact_verifier.execute_task(claim, source_result['sources'])
        
        # Step 3: Bias analysis
        bias_result = self.bias_analyzer.execute_task(claim, source_result['sources'])
        
        return {
            'sources': source_result,
            'verification': fact_result,
            'bias_analysis': bias_result,
            'workflow_type': 'sequential'
        }

    def _execute_parallel(self, claim: str, plan: Dict) -> Dict:
        """Execute workflow in parallel (simulated)"""
        self.logger.info("Executing parallel workflow")
        
        # Simulate parallel execution with threads (simplified)
        import threading
        import queue
        
        results = {}
        
        def run_source_hunter():
            results['sources'] = self.source_hunter.execute_task(claim, plan['agent_allocation']['source_hunter']['max_sources'])
        
        def run_initial_analysis():
            # Bias analysis can start immediately
            results['bias_analysis'] = self.bias_analyzer.execute_task(claim, [])
        
        # Start parallel tasks
        thread1 = threading.Thread(target=run_source_hunter)
        thread2 = threading.Thread(target=run_initial_analysis)
        
        thread1.start()
        thread2.start()
        
        thread1.join()
        thread2.join()
        
        # Now run fact verification with found sources
        results['verification'] = self.fact_verifier.execute_task(claim, results['sources']['sources'])
        
        # Update bias analysis with sources
        results['bias_analysis'] = self.bias_analyzer.execute_task(claim, results['sources']['sources'])
        
        results['workflow_type'] = 'parallel'
        return results

    def _execute_hierarchical(self, claim: str, plan: Dict) -> Dict:
        """Execute workflow hierarchically"""
        self.logger.info("Executing hierarchical workflow")
        
        # Level 1: Quick source hunt
        quick_sources = self.source_hunter.execute_task(claim, 3)
        
        # Level 2: Initial verification
        initial_verification = self.fact_verifier.execute_task(claim, quick_sources['sources'])
        
        # Level 3: Deep analysis if needed
        if initial_verification['verification']['confidence'] < 70:
            # Get more sources
            additional_sources = self.source_hunter.execute_task(claim, plan['agent_allocation']['source_hunter']['max_sources'])
            all_sources = quick_sources['sources'] + additional_sources['sources']
            
            # Re-verify with more sources
            final_verification = self.fact_verifier.execute_task(claim, all_sources)
            bias_result = self.bias_analyzer.execute_task(claim, all_sources)
        else:
            final_verification = initial_verification
            bias_result = self.bias_analyzer.execute_task(claim, quick_sources['sources'])
        
        return {
            'sources': quick_sources,
            'verification': final_verification,
            'bias_analysis': bias_result,
            'workflow_type': 'hierarchical'
        }

    def _compile_final_report(self, workflow_result: Dict) -> str:
        """Compile final human-readable report"""
        sources = workflow_result.get('sources', {})
        verification = workflow_result.get('verification', {})
        bias = workflow_result.get('bias_analysis', {})
        
        report = []
        report.append("=== FACT-CHECK REPORT ===\\n")
        
        # Sources section
        if sources.get('sources'):
            report.append(f"SOURCES FOUND: {len(sources['sources'])}")
            for i, source in enumerate(sources['sources'][:3], 1):
                report.append(f"{i}. {source.get('title', 'Unknown')} - Credibility: {source.get('credibility', 0):.1f}")
            report.append("")
        
        # Verification section
        if verification.get('verification'):
            verif = verification['verification']
            report.append(f"VERIFICATION RESULT: {verif.get('verdict', 'UNKNOWN')}")
            report.append(f"Confidence: {verif.get('confidence', 0)}%")
            report.append(f"Explanation: {verif.get('explanation', 'No explanation provided')}")
            report.append("")
        
        # Bias section
        if bias.get('bias_analysis'):
            bias_data = bias['bias_analysis']
            report.append(f"BIAS ANALYSIS:")
            report.append(f"Bias Level: {bias_data.get('bias_level', 'UNKNOWN')}")
            report.append(f"Source Credibility: {bias_data.get('source_credibility_avg', 0):.2f}")
            if bias_data.get('indicators'):
                report.append(f"Bias Indicators: {', '.join(bias_data['indicators'])}")
            report.append("")
        
        # Workflow info
        report.append(f"Workflow Type: {workflow_result.get('workflow_type', 'unknown').upper()}")
        
        return "\\n".join(report)

    def setup_continuous_learning(self):
        """Setup continuous learning (simplified for free version)"""
        self.logger.info("Continuous learning system initialized")

    def get_system_performance_report(self) -> Dict:
        """Get comprehensive system performance report"""
        insights = self.controller.get_performance_insights()
        
        return {
            'system_metrics': {
                'total_claims_processed': insights.get('total_sessions', 0),
                'average_success_rate': insights.get('avg_success_rate', 0.75),
                'improvement_trend': insights.get('improvement_trend', 'stable'),
                'best_strategy': insights.get('best_strategy', 'sequential_standard')
            },
            'current_strategy_weights': self.controller.strategy_weights,
            'last_updated': datetime.now().isoformat()
        }
