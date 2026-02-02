"""Reddit fetcher for DevDigest."""

import requests
from typing import List, Optional
from datetime import datetime
from .base import Article, ContentFetcher


class RedditFetcher(ContentFetcher):
    """Fetches posts from programming-related subreddits."""
    
    BASE_URL = "https://www.reddit.com"
    
    def __init__(self, subreddits: Optional[List[str]] = None):
        super().__init__("reddit")
        self.subreddits = subreddits or [
            "programming",
            "ExperiencedDevs",
            "netsec",
            "softwareengineering",
        ]
        self.headers = {
            'User-Agent': 'DevDigest/0.1.0 (Personal Content Aggregator)'
        }
    
    def fetch(self, limit: int = 30) -> List[Article]:
        """Fetch hot posts from configured subreddits."""
        articles = []
        posts_per_subreddit = max(1, limit // len(self.subreddits))
        
        for subreddit in self.subreddits:
            try:
                url = f"{self.BASE_URL}/r/{subreddit}/hot.json"
                params = {'limit': posts_per_subreddit * 2}  # Fetch extra for filtering
                
                response = requests.get(url, headers=self.headers, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    posts = data.get('data', {}).get('children', [])
                    
                    for post in posts[:posts_per_subreddit]:
                        post_data = post.get('data', {})
                        
                        # Skip self-posts without external links
                        if post_data.get('is_self', False):
                            continue
                        
                        url = post_data.get('url_overridden_by_dest') or post_data.get('url')
                        if not url or url.startswith('/r/'):
                            continue
                        
                        article = Article(
                            title=post_data.get('title', 'Untitled'),
                            url=url,
                            source='reddit',
                            score=float(post_data.get('score', 0)),
                            author=post_data.get('author'),
                            published_at=datetime.fromtimestamp(post_data.get('created_utc', 0))
                                if post_data.get('created_utc') else None
                        )
                        articles.append(article)
                        
                elif response.status_code == 429:
                    print(f"Reddit rate limit hit for r/{subreddit}. Skipping...")
                    continue
                else:
                    print(f"Error fetching r/{subreddit}: HTTP {response.status_code}")
                    
            except Exception as e:
                print(f"Error fetching from r/{subreddit}: {e}")
                continue
        
        return articles
