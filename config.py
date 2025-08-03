"""
Configuration for free version without API keys
"""
import os

# Free/Local Model Configuration
FREE_MODE = True

# Mock AI responses for testing without API keys
MOCK_RESPONSES = {
    "source_hunter": [
        "Found 3 relevant sources for the claim",
        "Reuters: Stock market data shows significant activity",
        "Bloomberg: Market indices reached new levels today",
        "Yahoo Finance: Trading volume increased substantially"
    ],
    "fact_verifier": [
        "Analysis complete: Claim requires verification against current market data",
        "Cross-referencing with multiple financial sources",
        "Confidence level: 75% - Market volatility makes exact verification challenging",
        "Recommendation: Partially verified - stock markets did see significant movement"
    ],
    "bias_analyzer": [
        "Bias analysis complete",
        "Language tone: Neutral to slightly positive",
        "Source credibility: High (financial news sources)",
        "Overall bias score: Low (2/10)"
    ]
}

# Simulated processing times
PROCESSING_TIMES = {
    "source_hunter": 2.5,
    "fact_verifier": 3.2,
    "bias_analyzer": 1.8,
    "controller": 0.5
}

# Free tools configuration
USE_REAL_WEB_SEARCH = True  # Can use real web search without AI
USE_MOCK_AI = True  # Use mock AI responses instead of real LLM
