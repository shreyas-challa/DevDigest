"""Blog RSS fetcher for DevDigest."""

import feedparser
import requests
from typing import List, Optional
from datetime import datetime
from .base import Article, ContentFetcher


class BlogFetcher(ContentFetcher):
    """Fetches articles from RSS feeds of developer blogs."""
    
    def __init__(self, feeds: Optional[List[str]] = None):
        super().__init__("blogs")
        self.feeds = feeds or [
            "https://danluu.com/atom.xml",
            "https://jvns.ca/atom.xml",
            "https://www.joelonsoftware.com/feed/",
            "https://blog.codinghorror.com/rss/",
        ]
    
    def fetch(self, limit: int = 30) -> List[Article]:
        """Fetch recent posts from configured RSS feeds."""
        articles = []
        posts_per_feed = max(1, limit // len(self.feeds))
        
        for feed_url in self.feeds:
            try:
                # Parse the RSS feed
                feed = feedparser.parse(feed_url)
                
                if feed.bozo and feed.bozo_exception:
                    print(f"Warning parsing {feed_url}: {feed.bozo_exception}")
                
                # Process entries
                for entry in feed.entries[:posts_per_feed]:
                    try:
                        # Get the URL
                        url = entry.get('link', '')
                        if not url:
                            continue
                        
                        # Get published date
                        published = None
                        if hasattr(entry, 'published_parsed') and entry.published_parsed:
                            published = datetime(*entry.published_parsed[:6])
                        elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                            published = datetime(*entry.updated_parsed[:6])
                        
                        # Get summary/description
                        summary = entry.get('summary', '') or entry.get('description', '')
                        # Clean up HTML if present
                        if summary:
                            summary = summary[:200] + '...' if len(summary) > 200 else summary
                        
                        article = Article(
                            title=entry.get('title', 'Untitled'),
                            url=url,
                            source='blogs',
                            score=0.0,  # RSS feeds don't have scores
                            author=entry.get('author', ''),
                            summary=summary if summary else None,
                            published_at=published
                        )
                        articles.append(article)
                        
                    except Exception as e:
                        print(f"Error processing entry from {feed_url}: {e}")
                        continue
                        
            except Exception as e:
                print(f"Error fetching from {feed_url}: {e}")
                continue
        
        return articles
