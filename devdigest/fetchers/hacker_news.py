"""Hacker News fetcher for DevDigest."""

import requests
from typing import List
from datetime import datetime
from .base import Article, ContentFetcher


class HackerNewsFetcher(ContentFetcher):
    """Fetches articles from Hacker News."""
    
    BASE_URL = "https://hacker-news.firebaseio.com/v0"
    
    def __init__(self):
        super().__init__("hacker_news")
    
    def fetch(self, limit: int = 30) -> List[Article]:
        """Fetch top stories from Hacker News."""
        articles = []
        
        try:
            # Get top story IDs
            response = requests.get(f"{self.BASE_URL}/topstories.json", timeout=10)
            response.raise_for_status()
            story_ids = response.json()[:limit * 2]  # Fetch extra for filtering
            
            # Fetch details for each story
            for story_id in story_ids[:limit]:
                try:
                    story_response = requests.get(
                        f"{self.BASE_URL}/item/{story_id}.json",
                        timeout=5
                    )
                    story_response.raise_for_status()
                    story = story_response.json()
                    
                    if story and story.get('url'):
                        article = Article(
                            title=story.get('title', 'Untitled'),
                            url=story['url'],
                            source='hacker_news',
                            score=float(story.get('score', 0)),
                            author=story.get('by'),
                            published_at=datetime.fromtimestamp(story.get('time', 0))
                                if story.get('time') else None
                        )
                        articles.append(article)
                        
                except Exception as e:
                    print(f"Error fetching story {story_id}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error fetching from Hacker News: {e}")
        
        return articles
