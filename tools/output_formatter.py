from crewai_tools import tool
from typing import Dict, List
import json
from datetime import datetime

@tool("report_formatter")
def report_formatter(verification_data: Dict) -> str:
    """
    Format fact-checking results into a structured, readable report.
    Takes verification data and creates a comprehensive formatted report.
    """
    try:
        report = []
        
        # Header
        report.append("=" * 60)
        report.append("FACT-CHECK REPORT")
        report.append("=" * 60)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Claim being checked
        claim = verification_data.get('claim', 'No claim provided')
        report.append(f"CLAIM: {claim}")
        report.append("")
        
        # Verdict
        verdict = verification_data.get('verdict', 'UNVERIFIED')
        confidence = verification_data.get('confidence_score', 0)
        report.append(f"VERDICT: {verdict}")
        report.append(f"CONFIDENCE: {confidence}%")
        report.append("")
        
        # Sources analyzed
        sources = verification_data.get('sources', [])
        report.append(f"SOURCES ANALYZED ({len(sources)}):")
        for i, source in enumerate(sources, 1):
            report.append(f"{i}. {source.get('source', 'Unknown')} - {source.get('credibility', 'Unknown')} credibility")
            report.append(f"   URL: {source.get('url', 'N/A')}")
        report.append("")
        
        # Key findings
        findings = verification_data.get('key_findings', [])
        if findings:
            report.append("KEY FINDINGS:")
            for finding in findings:
                report.append(f"• {finding}")
            report.append("")
        
        # Bias analysis
        bias_analysis = verification_data.get('bias_analysis', {})
        if bias_analysis:
            report.append("BIAS ANALYSIS:")
            for source, bias_info in bias_analysis.items():
                report.append(f"• {source}: {bias_info.get('bias_level', 'Unknown')} bias")
                if bias_info.get('patterns'):
                    report.append(f"  Patterns: {', '.join(bias_info['patterns'])}")
            report.append("")
        
        # Detailed analysis
        analysis = verification_data.get('detailed_analysis', '')
        if analysis:
            report.append("DETAILED ANALYSIS:")
            report.append(analysis)
            report.append("")
        
        # Recommendations
        recommendations = verification_data.get('recommendations', [])
        if recommendations:
            report.append("RECOMMENDATIONS:")
            for rec in recommendations:
                report.append(f"• {rec}")
            report.append("")
        
        report.append("=" * 60)
        
        return '\n'.join(report)
        
    except Exception as e:
        return f"Report formatting failed: {str(e)}"

@tool("json_exporter")
def json_exporter(data: Dict, filename: str = None) -> str:
    """
    Export fact-checking results to JSON format for further analysis.
    """
    try:
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"fact_check_{timestamp}.json"
        
        # Ensure output directory exists
        import os
        os.makedirs('output', exist_ok=True)
        
        filepath = f"output/{filename}"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        return f"Results exported to {filepath}"
        
    except Exception as e:
        return f"Export failed: {str(e)}"