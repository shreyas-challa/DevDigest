"""Configuration management for DevDigest."""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, List

DEFAULT_CONFIG = {
    "articles_per_digest": 20,
    "sources": {
        "hacker_news": True,
        "reddit": True,
        "blogs": True,
    },
    "topics": {
        "swe": 1.0,
        "cs_theory": 0.8,
        "dev_culture": 1.0,
        "architecture": 0.9,
        "security": 0.6,
        "ai_ml": 0.7,
        "career": 0.8,
    },
    "content_types": {
        "opinion": 1.0,
        "analysis": 1.0,
        "ideas": 1.0,
        "news": 0.5,
        "tutorial": 0.2,
        "implementation": 0.1,
    },
    "subreddits": [
        "programming",
        "ExperiencedDevs",
        "netsec",
        "softwareengineering",
        "coding",
    ],
    "blogs": [
        "https://danluu.com/atom.xml",
        "https://jvns.ca/atom.xml",
        "https://www.joelonsoftware.com/feed/",
        "https://blog.codinghorror.com/rss/",
    ],
    "notifications": {
        "enabled": False,
        "time": "09:00",
    },
}


class Config:
    """Configuration manager."""
    
    def __init__(self):
        self.config_dir = Path.home() / ".devdigest"
        self.config_file = self.config_dir / "config.yaml"
        self._config = None
    
    def _ensure_config_dir(self):
        """Ensure config directory exists."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
    
    def load(self) -> Dict[str, Any]:
        """Load configuration from file or create default."""
        if self._config is not None:
            return self._config
        
        self._ensure_config_dir()
        
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                self._config = yaml.safe_load(f)
        else:
            self._config = DEFAULT_CONFIG.copy()
            self.save()
        
        return self._config
    
    def save(self):
        """Save current configuration to file."""
        self._ensure_config_dir()
        with open(self.config_file, 'w') as f:
            yaml.dump(self._config, f, default_flow_style=False)
    
    def get(self, key: str, default=None):
        """Get a configuration value."""
        config = self.load()
        keys = key.split('.')
        value = config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any):
        """Set a configuration value."""
        config = self.load()
        keys = key.split('.')
        
        # Navigate to the parent of the target key
        target = config
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        
        # Set the value
        target[keys[-1]] = value
        self._config = config
        self.save()
    
    def get_articles_per_digest(self) -> int:
        """Get number of articles per digest."""
        result = self.get("articles_per_digest", 20)
        if isinstance(result, int):
            return result
        elif isinstance(result, str) and result.isdigit():
            return int(result)
        return 20
    
    def get_enabled_sources(self) -> List[str]:
        """Get list of enabled content sources."""
        sources = self.get("sources", {})
        if isinstance(sources, dict):
            return [name for name, enabled in sources.items() if enabled]
        return []
    
    def get_topic_weights(self) -> Dict[str, float]:
        """Get topic preference weights."""
        result = self.get("topics", {})
        return result if isinstance(result, dict) else {}
    
    def get_content_type_weights(self) -> Dict[str, float]:
        """Get content type preference weights."""
        result = self.get("content_types", {})
        return result if isinstance(result, dict) else {}
    
    def get_subreddits(self) -> List[str]:
        """Get list of subreddits to monitor."""
        result = self.get("subreddits", [])
        return result if isinstance(result, list) else []
    
    def get_blogs(self) -> List[str]:
        """Get list of blog RSS feeds."""
        result = self.get("blogs", [])
        return result if isinstance(result, list) else []
    
    def is_notifications_enabled(self) -> bool:
        """Check if daily notifications are enabled."""
        result = self.get("notifications.enabled", False)
        return bool(result) if result is not None else False
    
    def set_notifications_enabled(self, enabled: bool):
        """Enable or disable daily notifications."""
        self.set("notifications.enabled", enabled)


# Global config instance
config = Config()
