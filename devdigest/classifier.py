"""LLM-based content classifier for DevDigest.

This module uses LLM to classify and rank articles based on their content type
and interestingness for experienced developers.
"""

import os
import json
import requests
from typing import List, Dict
from dataclasses import asdict
from devdigest.fetchers.base import Article
from devdigest.config import config


class ContentClassifier:
    """Classifies and scores articles using LLM."""
    
    # Default topics we care about
    TOPICS = [
        "swe", "cs_theory", "dev_culture", "architecture", 
        "security", "ai_ml", "career", "other"
    ]
    
    # Content types we want to identify
    CONTENT_TYPES = [
        "opinion", "analysis", "ideas", "news", 
        "tutorial", "implementation", "other"
    ]
    
    def __init__(self):
        self.topic_weights = config.get_topic_weights()
        self.content_type_weights = config.get_content_type_weights()
    
    def classify_article(self, article: Article) -> Dict:
        """
        Classify a single article using LLM.
        
        Returns a dict with:
        - topics: List of relevant topics
        - content_type: Primary content type
        - interestingness_score: 0-100 score for how interesting this is
        - reasoning: Brief explanation of the classification
        """
        # For now, use a simple heuristic-based approach
        # In production, you'd call an LLM API here
        
        title_lower = article.title.lower()
        
        # Simple keyword-based classification
        topics = []
        if any(word in title_lower for word in ['security', 'vulnerability', 'exploit', 'hack']):
            topics.append('security')
        if any(word in title_lower for word in ['ai', 'ml', 'machine learning', 'llm', 'gpt']):
            topics.append('ai_ml')
        if any(word in title_lower for word in ['architecture', 'system', 'design', 'scale']):
            topics.append('architecture')
        if any(word in title_lower for word in ['career', 'interview', 'salary', 'job']):
            topics.append('career')
        if any(word in title_lower for word in ['theory', 'algorithm', 'complexity']):
            topics.append('cs_theory')
        if any(word in title_lower for word in ['culture', 'team', 'management', 'process']):
            topics.append('dev_culture')
        if any(word in title_lower for word in ['engineering', 'software', 'code', 'programming']):
            topics.append('swe')
        
        if not topics:
            topics.append('other')
        
        # Content type detection
        content_type = 'other'
        if any(word in title_lower for word in ['why', 'how we', 'lessons', 'thoughts', 'opinion']):
            content_type = 'opinion'
        elif any(word in title_lower for word in ['analysis', 'deep dive', 'explained']):
            content_type = 'analysis'
        elif any(word in title_lower for word in ['idea', 'proposal', 'future', 'vision']):
            content_type = 'ideas'
        elif any(word in title_lower for word in ['announcing', 'released', 'launched', 'new']):
            content_type = 'news'
        elif any(word in title_lower for word in ['tutorial', 'guide', 'how to', 'learn']):
            content_type = 'tutorial'
        elif any(word in title_lower for word in ['implementation', 'source code', 'github']):
            content_type = 'implementation'
        
        # Calculate interestingness score
        interestingness = self._calculate_interestingness(
            article, topics, content_type
        )
        
        return {
            'topics': topics,
            'content_type': content_type,
            'interestingness_score': interestingness,
            'reasoning': f"Detected as {content_type} about {', '.join(topics)}"
        }
    
    def _calculate_interestingness(
        self, article: Article, topics: List[str], content_type: str
    ) -> float:
        """
        Calculate how interesting an article is based on:
        - Content type preferences (opinion/analysis > tutorials)
        - Topic preferences (user-configured weights)
        - Source score (upvotes, etc.)
        """
        score = 50.0  # Base score
        
        # Content type weight
        type_weight = self.content_type_weights.get(content_type, 0.5)
        score += type_weight * 20
        
        # Topic weights
        topic_score = 0
        for topic in topics:
            weight = self.topic_weights.get(topic, 0.5)
            topic_score += weight * 10
        score += topic_score / max(len(topics), 1)
        
        # Source score bonus (normalized)
        if article.score > 0:
            # Log scale for score to avoid huge numbers dominating
            import math
            score += min(math.log10(article.score + 1) * 5, 20)
        
        # Penalize very short titles (likely low quality)
        if len(article.title) < 20:
            score -= 10
        
        return min(max(score, 0), 100)  # Clamp to 0-100
    
    def rank_articles(self, articles: List[Article]) -> List[Article]:
        """
        Classify and rank a list of articles.
        
        Returns articles sorted by interestingness score (highest first).
        """
        for article in articles:
            classification = self.classify_article(article)
            article.topics = classification['topics']
            article.content_type = classification['content_type']
            article.interestingness_score = classification['interestingness_score']
        
        # Sort by interestingness score
        return sorted(articles, key=lambda a: a.interestingness_score, reverse=True)
