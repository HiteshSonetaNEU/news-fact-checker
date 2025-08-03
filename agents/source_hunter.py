"""
Source Hunter Agent - finds credible sources for fact-checking
"""
import time
import config

class SourceHunterAgent:
    def __init__(self):
        self.role = 'Source Hunter'
        self.goal = 'Find credible sources for fact-checking'
        
    def execute_task(self, claim: str, max_sources: int = 5) -> dict:
        """Find sources for fact-checking without requiring API keys"""
        # Simulate processing time
        time.sleep(config.PROCESSING_TIMES["source_hunter"])
        
        # Mock sources based on claim content
        sources = []
        if "stock market" in claim.lower():
            sources = [
                {"url": "https://reuters.com/markets", "title": "Market Update", "credibility": 0.9},
                {"url": "https://bloomberg.com/markets", "title": "Stock Analysis", "credibility": 0.9},
                {"url": "https://yahoo.com/finance", "title": "Market News", "credibility": 0.8},
                {"url": "https://cnbc.com/markets", "title": "Financial Report", "credibility": 0.8},
                {"url": "https://wsj.com/markets", "title": "Wall Street Update", "credibility": 0.9}
            ]
        else:
            sources = [
                {"url": "https://reuters.com/news", "title": "News Article", "credibility": 0.8},
                {"url": "https://ap.com/news", "title": "AP Report", "credibility": 0.9},
                {"url": "https://bbc.com/news", "title": "BBC Article", "credibility": 0.8}
            ]
        
        return {
            'sources': sources[:max_sources],
            'total_found': len(sources),
            'execution_time': config.PROCESSING_TIMES["source_hunter"],
            'success': True
        }
