#!/usr/bin/env python3
"""
News Fact-Checker: CrewAI Implementation
Enhanced main application with reinforcement learning and multi-execution modes
"""

import os
import sys
import argparse
import json
import time
from datetime import datetime
from dotenv import load_dotenv
from workflows.fact_check_workflow import FactCheckWorkflow
from agents.controller_agent import ControllerAgent
import logging

def setup_environment():
    """Setup environment and configuration"""
    load_dotenv()
    
    # Create all necessary directories
    directories = ['output', 'logs', 'cache', 'models']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def run_performance_optimization():
    """Run system optimization and parameter tuning"""
    print("🔧 Running Performance Optimization...")
    
    workflow = FactCheckWorkflow()
    
    # Test different parameter configurations
    optimization_configs = [
        {'max_sources': 3, 'confidence_threshold': 0.6, 'timeout': 30},
        {'max_sources': 5, 'confidence_threshold': 0.7, 'timeout': 45},
        {'max_sources': 7, 'confidence_threshold': 0.8, 'timeout': 60}
    ]
    
    best_config = None
    best_score = 0
    
    test_claim = "The unemployment rate changed last month"
    
    for config in optimization_configs:
        print(f"Testing config: {config}")
        
        # Temporarily update workflow configuration
        start_time = time.time()
        result = workflow.fact_check_claim(test_claim)
        processing_time = time.time() - start_time
        
        # Calculate optimization score
        time_score = max(0, 100 - processing_time)  # Prefer faster processing
        success_score = 100 if 'result' in result else 0
        
        total_score = (time_score * 0.4) + (success_score * 0.6)
        
        print(f"  Score: {total_score:.1f} (Time: {processing_time:.1f}s)")
        
        if total_score > best_score:
            best_score = total_score
            best_config = config
    
    print(f"Best configuration: {best_config} (Score: {best_score:.1f})")
    
    # Save optimal configuration
    with open('output/optimal_config.json', 'w') as f:
        json.dump(best_config, f, indent=2)
    
    return best_config

def demonstrate_learning_progression():
    """Demonstrate reinforcement learning and improvement over time"""
    print("🧠 Demonstrating Learning Progression...")
    
    workflow = FactCheckWorkflow()
    workflow.setup_continuous_learning()  # Start background learning
    
    # Test claims that will help demonstrate learning
    learning_test_claims = [
        "The stock market reached record highs this week",
        "A new medical study shows promising results",
        "Technology companies reported strong quarterly earnings",
        "Climate change policies were announced yesterday",
        "Election results were certified in multiple states"
    ]
    
    initial_performance = []
    
    print("Initial performance baseline:")
    for i, claim in enumerate(learning_test_claims):
        start_time = time.time()
        result = workflow.fact_check_claim(claim)
        processing_time = time.time() - start_time
        
        performance_metrics = {
            'claim_index': i,
            'processing_time': processing_time,
            'execution_mode': result.get('execution_mode', 'unknown'),
            'strategy': result.get('strategy', 'unknown')
        }
        
        initial_performance.append(performance_metrics)
        print(f"  Claim {i+1}: {processing_time:.1f}s ({result.get('execution_mode', 'unknown')})")
    
    # Get learning insights
    insights = workflow.controller.get_performance_insights()
    print(f"\nLearning insights:")
    print(f"  Average success rate: {insights.get('avg_success_rate', 0):.2f}")
    print(f"  Best strategy: {insights.get('best_strategy', 'unknown')}")
    print(f"  Improvement trend: {insights.get('improvement_trend', 'unknown')}")
    
    # Save learning demonstration results
    learning_demo_results = {
        'initial_performance': initial_performance,
        'learning_insights': insights,
        'strategy_weights': workflow.controller.strategy_weights,
        'timestamp': datetime.now().isoformat()
    }
    
    with open('output/learning_demonstration.json', 'w') as f:
        json.dump(learning_demo_results, f, indent=2)
    
    print("Learning demonstration complete. Results saved to output/learning_demonstration.json")

def run_comprehensive_demo():
    """Run comprehensive demonstration of all features"""
    print("🎬 Comprehensive System Demonstration")
    print("="*50)
    
    workflow = FactCheckWorkflow()
    
    # Demonstrate different execution modes
    demo_claim = "Electric vehicle adoption increased significantly in 2024"
    
    print("1. Testing Sequential Execution:")
    result_seq = workflow.fact_check_claim(demo_claim, execution_mode='sequential')
    print(f"   Time: {result_seq.get('execution_time', 0):.1f}s")
    
    print("2. Testing Parallel Execution:")
    result_par = workflow.fact_check_claim(demo_claim, execution_mode='parallel')
    print(f"   Time: {result_par.get('execution_time', 0):.1f}s")
    
    print("3. Testing Hierarchical Execution:")
    result_hier = workflow.fact_check_claim(demo_claim, execution_mode='hierarchical')
    print(f"   Time: {result_hier.get('execution_time', 0):.1f}s")
    
    print("4. Testing Adaptive Mode (AI chooses best approach):")
    result_adaptive = workflow.fact_check_claim(demo_claim, execution_mode='adaptive')
    print(f"   Chosen mode: {result_adaptive.get('execution_mode', 'unknown')}")
    print(f"   Time: {result_adaptive.get('execution_time', 0):.1f}s")
    
    # Demonstrate custom tool effectiveness
    print("\n5. Custom Bias Detection Tool Demo:")
    bias_test_texts = [
        "Officials announced new policies today.",
        "Politicians failed to address the devastating crisis that will destroy our economy!"
    ]
    
    for text in bias_test_texts:
        from tools.bias_detector import bias_detection_tool
        bias_result = bias_detection_tool(text)
        print(f"   Text: '{text[:50]}...'")
        print(f"   Bias Level: {bias_result['bias_level']} (Score: {bias_result['bias_score']})")
    
    # Show system learning
    print("\n6. System Learning Demonstration:")
    performance_report = workflow.get_system_performance_report()
    print(f"   Total claims processed: {performance_report['system_metrics']['total_claims_processed']}")
    print(f"   Current best strategy: {performance_report.get('current_strategy_weights', {})}")
    
    return {
        'sequential': result_seq,
        'parallel': result_par,
        'hierarchical': result_hier,
        'adaptive': result_adaptive,
        'performance_report': performance_report
    }

def main():
    """Enhanced main application function"""
    setup_environment()
    
    parser = argparse.ArgumentParser(description='News Fact-Checker with Advanced Features')
    parser.add_argument('--claim', type=str, help='Claim to fact-check')
    parser.add_argument('--batch', type=str, help='File with multiple claims (one per line)')
    parser.add_argument('--interactive', action='store_true', help='Interactive mode')
    parser.add_argument('--mode', choices=['sequential', 'parallel', 'hierarchical', 'adaptive'], 
                       default='adaptive', help='Execution mode')
    parser.add_argument('--optimize', action='store_true', help='Run performance optimization')
    parser.add_argument('--demo', action='store_true', help='Run comprehensive demonstration')
    parser.add_argument('--learning', action='store_true', help='Demonstrate learning progression')
    parser.add_argument('--evaluate', action='store_true', help='Run evaluation suite')
    
    args = parser.parse_args()
    
    # Initialize workflow
    workflow = FactCheckWorkflow()
    
    if args.optimize:
        # Performance optimization mode
        best_config = run_performance_optimization()
        print(f"Optimization complete. Best configuration: {best_config}")
        
    elif args.learning:
        # Learning demonstration mode
        demonstrate_learning_progression()
        
    elif args.demo:
        # Comprehensive demo mode
        demo_results = run_comprehensive_demo()
        
        # Save demo results
        with open('output/demo_results.json', 'w') as f:
            json.dump(demo_results, f, indent=2, default=str)
        
    elif args.evaluate:
        # Evaluation suite mode
        from tests.test_system import run_comprehensive_evaluation
        evaluation_results = run_comprehensive_evaluation()
        
    elif args.claim:
        # Single claim mode with specified execution mode
        print(f"Fact-checking claim: {args.claim}")
        print(f"Execution mode: {args.mode}")
        
        result = workflow.fact_check_claim(args.claim, execution_mode=args.mode)
        
        print("\n" + "="*80)
        print("FACT-CHECK COMPLETE")
        print("="*80)
        print(f"Execution Mode: {result.get('execution_mode', 'unknown')}")
        print(f"Strategy Used: {result.get('strategy', 'unknown')}")
        print(f"Processing Time: {result.get('execution_time', 0):.2f}s")
        print("\nResult:")
        print(result.get('result', result.get('error', 'Unknown error')))
        
        # Show performance insights if available
        if 'performance_insights' in result:
            insights = result['performance_insights']
            print(f"\nPerformance Insights:")
            print(f"  Success Rate: {insights.get('avg_success_rate', 0):.2f}")
            print(f"  Improvement Trend: {insights.get('improvement_trend', 'unknown')}")
        
    elif args.batch:
        # Batch processing mode
        try:
            with open(args.batch, 'r') as f:
                claims = [line.strip() for line in f if line.strip()]
            
            print(f"Processing {len(claims)} claims in batch mode...")
            print(f"Execution mode: {args.mode}")
            
            batch_start = time.time()
            results = []
            
            for i, claim in enumerate(claims):
                print(f"\nProcessing claim {i+1}/{len(claims)}: {claim}")
                result = workflow.fact_check_claim(claim, execution_mode=args.mode)
                results.append(result)
            
            total_time = time.time() - batch_start
            
            # Save batch results with comprehensive metrics
            batch_results = {
                'claims_processed': len(claims),
                'total_processing_time': total_time,
                'average_time_per_claim': total_time / len(claims),
                'execution_mode': args.mode,
                'results': results,
                'performance_summary': workflow.get_system_performance_report(),
                'timestamp': datetime.now().isoformat()
            }
            
            with open('output/batch_results.json', 'w') as f:
                json.dump(batch_results, f, indent=2, default=str)
            
            print(f"\nBatch processing complete!")
            print(f"Total time: {total_time:.1f}s")
            print(f"Average per claim: {total_time/len(claims):.1f}s")
            print(f"Results saved to output/batch_results.json")
            
        except FileNotFoundError:
            print(f"Error: File {args.batch} not found")
            
    elif args.interactive:
        # Enhanced interactive mode
        print("🗞️  News Fact-Checker Interactive Mode")
        print("Enhanced with learning capabilities and multiple execution modes")
        print("Commands: 'quit' to exit, 'mode <mode>' to change execution mode, 'stats' for performance")
        
        current_mode = 'adaptive'
        
        while True:
            user_input = input(f"\n[{current_mode}] Enter claim: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            elif user_input.lower().startswith('mode '):
                new_mode = user_input.split(' ', 1)[1]
                if new_mode in ['sequential', 'parallel', 'hierarchical', 'adaptive']:
                    current_mode = new_mode
                    print(f"Execution mode changed to: {current_mode}")
                else:
                    print("Invalid mode. Choose: sequential, parallel, hierarchical, adaptive")
                continue
            elif user_input.lower() == 'stats':
                performance_report = workflow.get_system_performance_report()
                print("\nPerformance Statistics:")
                print(f"  Claims processed: {performance_report['system_metrics']['total_claims_processed']}")
                print(f"  Average success rate: {performance_report['system_metrics']['average_success_rate']:.2f}")
                print(f"  Current best strategy: {performance_report.get('current_strategy_weights', {})}")
                continue
                
            if user_input:
                print(f"\nFact-checking: {user_input}")
                print(f"Mode: {current_mode}")
                
                start_time = time.time()
                result = workflow.fact_check_claim(user_input, execution_mode=current_mode)
                processing_time = time.time() - start_time
                
                print(f"Processing time: {processing_time:.1f}s")
                print("\nResult:")
                print(result.get('result', result.get('error', 'Unknown error')))
    
    else:
        # Enhanced default demo
        demo_claims = [
            "The unemployment rate decreased by 2% last month",
            "COVID-19 vaccines are 95% effective against severe illness",
            "Bitcoin reached $100,000 yesterday",
            "Electric vehicle sales doubled globally in 2024",
            "A new study shows coffee prevents heart disease"
        ]
        
        print("🗞️  News Fact-Checker Enhanced Demo")
        print("Demonstrating all features: multi-mode execution, learning, and bias detection")
        print("="*80)
        
        for i, claim in enumerate(demo_claims):
            print(f"\nDemo {i+1}/{len(demo_claims)}: {claim}")
            
            # Use different execution modes for demo
            modes = ['sequential', 'parallel', 'hierarchical', 'adaptive']
            chosen_mode = modes[i % len(modes)]
            
            print(f"Execution mode: {chosen_mode}")
            
            start_time = time.time()
            result = workflow.fact_check_claim(claim, execution_mode=chosen_mode)
            processing_time = time.time() - start_time
            
            print(f"Time: {processing_time:.1f}s | Mode: {result.get('execution_mode', 'unknown')}")
            print("Result preview:", str(result.get('result', 'Error'))[:100] + "...")
            print("-" * 60)
        
        # Show final learning state
        print("\nSystem Learning Summary:")
        performance_report = workflow.get_system_performance_report()
        print(f"  Total sessions: {performance_report['system_metrics']['total_claims_processed']}")
        print(f"  Performance trend: {performance_report['system_metrics']['improvement_trend']}")
        print(f"  Strategy preferences: {performance_report['current_strategy_weights']}")

if __name__ == "__main__":
    main()