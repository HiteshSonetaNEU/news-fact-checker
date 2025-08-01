from crewai_tools import tool
import nltk
from textblob import TextBlob
import re
from typing import Dict, List
from collections import Counter

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('vader_lexicon', quiet=True)
except:
    pass

@tool("text_analysis_tool")
def text_analysis_tool(text: str) -> Dict:
    """
    Analyze text content for various linguistic patterns and extract key information.
    Returns sentiment, readability, key phrases, and other metrics.
    """
    try:
        if not text or len(text.strip()) < 10:
            return {'error': 'Text too short for analysis'}
            
        blob = TextBlob(text)
        
        # Basic metrics
        word_count = len(text.split())
        sentence_count = len(blob.sentences)
        
        # Sentiment analysis
        sentiment = blob.sentiment
        
        # Extract key phrases (simple approach)
        words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
        stop_words = {'that', 'this', 'with', 'from', 'they', 'been', 'have', 'were', 'said', 'each', 'which', 'their', 'what', 'will'}
        filtered_words = [word for word in words if word not in stop_words]
        key_phrases = [word for word, count in Counter(filtered_words).most_common(10)]
        
        # Readability estimate (simple)
        avg_sentence_length = word_count / max(sentence_count, 1)
        readability_score = max(0, min(100, 100 - (avg_sentence_length - 15) * 2))
        
        # Extract quotes
        quotes = re.findall(r'"([^"]*)"', text)
        
        return {
            'word_count': word_count,
            'sentence_count': sentence_count,
            'sentiment_polarity': round(sentiment.polarity, 3),
            'sentiment_subjectivity': round(sentiment.subjectivity, 3),
            'readability_score': round(readability_score, 1),
            'key_phrases': key_phrases[:5],
            'quotes': quotes[:3],
            'avg_sentence_length': round(avg_sentence_length, 1)
        }
        
    except Exception as e:
        return {'error': f'Text analysis failed: {str(e)}'}

@tool("content_summarizer")
def content_summarizer(text: str, max_sentences: int = 3) -> str:
    """
    Summarize text content to key points.
    Returns a concise summary of the main points.
    """
    try:
        if not text or len(text.strip()) < 50:
            return "Text too short to summarize"
            
        blob = TextBlob(text)
        sentences = [str(sentence) for sentence in blob.sentences]
        
        if len(sentences) <= max_sentences:
            return ' '.join(sentences)
            
        # Simple extractive summarization
        # Score sentences by length and position
        scored_sentences = []
        for i, sentence in enumerate(sentences):
            word_count = len(sentence.split())
            position_score = 1 - (i / len(sentences))  # Earlier sentences get higher score
            length_score = min(1, word_count / 20)  # Prefer sentences with 15-25 words
            
            total_score = (position_score * 0.6) + (length_score * 0.4)
            scored_sentences.append((sentence, total_score))
        
        # Select top sentences
        scored_sentences.sort(key=lambda x: x[1], reverse=True)
        summary_sentences = [sent[0] for sent in scored_sentences[:max_sentences]]
        
        return ' '.join(summary_sentences)
        
    except Exception as e:
        return f"Summarization failed: {str(e)}"