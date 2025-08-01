from crewai_tools import tool
import requests
from bs4 import BeautifulSoup
import time
from typing import List, Dict
from urllib.parse import quote_plus
import logging

@tool("web_search_tool")
def web_search_tool(query: str) -> List[Dict]:
    """
    Search for news articles related to the query using free web search.
    Returns a list of articles with title, URL, snippet, and source.
    """
    try:
        # Use DuckDuckGo search (free alternative)
        search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query + ' news')}"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(search_url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        results = []
        result_items = soup.find_all('div', class_='web-result')[:5]  # Limit to 5 results
        
        for item in result_items:
            try:
                title_elem = item.find('a', class_='result__a')
                snippet_elem = item.find('a', class_='result__snippet')
                
                if title_elem and snippet_elem:
                    title = title_elem.get_text(strip=True)
                    url = title_elem.get('href')
                    snippet = snippet_elem.get_text(strip=True)
                    
                    # Extract domain for source
                    domain = url.split('/')[2] if url.startswith('http') else 'Unknown'
                    
                    results.append({
                        'title': title,
                        'url': url,
                        'snippet': snippet,
                        'source': domain,
                        'search_query': query
                    })
                    
            except Exception as e:
                logging.warning(f"Error parsing search result: {e}")
                continue
                
        return results
        
    except Exception as e:
        logging.error(f"Web search error: {e}")
        return []

@tool("fetch_article_content")
def fetch_article_content(url: str) -> Dict:
    """
    Fetch and extract main content from a news article URL.
    Returns article text, title, and metadata.
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract title
        title = soup.find('title')
        title_text = title.get_text(strip=True) if title else "No title found"
        
        # Extract article content (common selectors)
        content_selectors = [
            'article', '.article-content', '.story-body', '.entry-content',
            '.post-content', '.content', 'main', '.article-body'
        ]
        
        article_text = ""
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                # Remove script and style elements
                for script in content_elem(["script", "style"]):
                    script.extract()
                article_text = content_elem.get_text(strip=True)
                break
        
        # Fallback: get all paragraph text
        if not article_text:
            paragraphs = soup.find_all('p')
            article_text = ' '.join([p.get_text(strip=True) for p in paragraphs])
        
        return {
            'url': url,
            'title': title_text,
            'content': article_text[:5000],  # Limit content length
            'word_count': len(article_text.split()),
            'status': 'success'
        }
        
    except Exception as e:
        logging.error(f"Article fetch error for {url}: {e}")
        return {
            'url': url,
            'title': 'Error fetching article',
            'content': '',
            'word_count': 0,
            'status': 'error',
            'error': str(e)
        }