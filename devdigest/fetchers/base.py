"""Base classes for content fetchers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime


@dataclass
class Article:
    """Represents a fetched article."""
    title: str
    url: str
    source: str  # e.g., 'hacker_news', 'reddit', 'blog'
    score: float = 0.0  # Initial score from source (upvotes, etc.)
    author: Optional[str] = None
    summary: Optional[str] = None
    published_at: Optional[datetime] = None
    topics: Optional[List[str]] = None
    content_type: Optional[str] = None  # 'opinion', 'analysis', 'news', etc.
    interestingness_score: float = 0.0  # Score from LLM classifier
    
    def __post_init__(self):
        if self.topics is None:
            self.topics = []


class ContentFetcher(ABC):
    """Abstract base class for content fetchers."""
    
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    def fetch(self, limit: int = 30) -> List[Article]:
        """
        Fetch articles from the source.
        
        Args:
            limit: Maximum number of articles to fetch
            
        Returns:
            List of Article objects
        """
        pass
    
    def is_available(self) -> bool:
        """Check if this fetcher is available (e.g., API keys configured)."""
        return True
