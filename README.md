# DevDigest

A curated daily digest for developers focused on opinions, ideas, and insights rather than tutorials and implementations.

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Get your daily digest
devdigest digest

# Get more articles if you didn't like the first batch
devdigest more

# Configure preferences
devdigest config

# Toggle daily notifications on/off
devdigest notify on
devdigest notify off
```

## Features

- Aggregates from Hacker News, Reddit, and curated blogs
- LLM-powered filtering for high-quality opinion pieces and insights
- Windows-compatible clickable links
- ~20 articles per digest (configurable)
- Stateless - no tracking of what you've read
- Focus on SWE/CS ideas and state of the dev world

## Configuration

Edit `~/.devdigest/config.yaml` to customize:
- Number of articles per digest
- Content sources
- Topic preferences
- Notification settings
