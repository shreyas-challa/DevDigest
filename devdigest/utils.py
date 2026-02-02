"""Utility functions for DevDigest."""

import os
import platform
import subprocess
import webbrowser
from typing import Optional
from urllib.parse import urlparse


def open_link(url: str) -> bool:
    """
    Open a URL in the default browser.
    Works on Windows, macOS, and Linux.
    
    Args:
        url: The URL to open
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Validate URL
        result = urlparse(url)
        if not all([result.scheme, result.netloc]):
            return False
        
        system = platform.system()
        
        if system == "Windows":
            # On Windows, use start command
            os.startfile(url)
        elif system == "Darwin":
            # On macOS, use open command
            subprocess.run(["open", url], check=True)
        else:
            # On Linux, try xdg-open first, then webbrowser
            try:
                subprocess.run(["xdg-open", url], check=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                webbrowser.open(url)
        
        return True
    except Exception as e:
        print(f"Error opening link: {e}")
        return False


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate text to max_length characters."""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_score(score: float) -> str:
    """Format a score for display."""
    return f"{score:.2f}"


def clean_url(url: str) -> str:
    """Clean and validate a URL."""
    url = url.strip()
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    return url
