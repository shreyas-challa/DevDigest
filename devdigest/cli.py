"""Main CLI for DevDigest."""

import click
import json
import os
import sys
from typing import List, Optional
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from devdigest.fetchers import HackerNewsFetcher, RedditFetcher, BlogFetcher
from devdigest.classifier import ContentClassifier
from devdigest.config import config
from devdigest.utils import truncate_text, open_link

console = Console()

# Store last digest for opening articles by number
LAST_DIGEST_FILE = Path.home() / ".devdigest" / "last_digest.json"

def save_last_digest(articles: List):
    """Save the last digest to a file for opening by number."""
    data = [
        {
            "title": a.title,
            "url": a.url,
            "source": a.source,
            "content_type": a.content_type,
            "interestingness_score": a.interestingness_score
        }
        for a in articles
    ]
    with open(LAST_DIGEST_FILE, 'w') as f:
        json.dump(data, f)

def load_last_digest() -> List[dict]:
    """Load the last digest from file."""
    if LAST_DIGEST_FILE.exists():
        with open(LAST_DIGEST_FILE, 'r') as f:
            return json.load(f)
    return []


def get_clickable_link(url: str, text: Optional[str] = None) -> str:
    """Create a clickable link for Windows terminal."""
    if text is None:
        text = url
    # Use OSC 8 escape sequence for clickable links
    return f"\033]8;;{url}\033\\{text}\033]8;;\033\\"


@click.group()
def cli():
    """DevDigest - Curated daily digest for developers."""
    pass


@cli.command()
@click.option('--count', '-n', default=None, type=int, help='Number of articles to show')
def digest(count):
    """Get your daily digest of curated articles."""
    articles_per_digest = count or config.get_articles_per_digest()
    
    console.print()
    console.print(Panel.fit(
        "[bold blue]DevDigest[/bold blue] - Your daily curated content",
        border_style="blue"
    ))
    console.print()
    
    # Fetch from all enabled sources
    all_articles = []
    enabled_sources = config.get_enabled_sources()
    
    console.print("[dim]Fetching articles...[/dim]")
    
    if 'hacker_news' in enabled_sources:
        hn_fetcher = HackerNewsFetcher()
        articles = hn_fetcher.fetch(limit=articles_per_digest * 2)
        console.print(f"  [green]OK[/green] Fetched {len(articles)} from Hacker News")
        all_articles.extend(articles)
    
    if 'reddit' in enabled_sources:
        reddit_fetcher = RedditFetcher(subreddits=config.get_subreddits())
        articles = reddit_fetcher.fetch(limit=articles_per_digest * 2)
        console.print(f"  [green]OK[/green] Fetched {len(articles)} from Reddit")
        all_articles.extend(articles)
    
    if 'blogs' in enabled_sources:
        blog_fetcher = BlogFetcher(feeds=config.get_blogs())
        articles = blog_fetcher.fetch(limit=articles_per_digest * 2)
        console.print(f"  [green]OK[/green] Fetched {len(articles)} from blogs")
        all_articles.extend(articles)
    
    if not all_articles:
        console.print("[red]No articles found. Check your internet connection.[/red]")
        return
    
    console.print("[dim]Analyzing content quality...[/dim]")
    
    # Classify and rank articles
    classifier = ContentClassifier()
    ranked_articles = classifier.rank_articles(all_articles)
    
    console.print()
    
    # Display top articles
    display_articles(ranked_articles[:articles_per_digest])
    
    # Save for later opening
    save_last_digest(ranked_articles[:articles_per_digest])
    
    console.print()
    console.print(f"[dim]Showing top {articles_per_digest} of {len(ranked_articles)} articles[/dim]")
    console.print("[dim]Run 'devdigest more' to see additional articles[/dim]")
    console.print("[dim]Run 'devdigest view <number>' to open an article in your browser[/dim]")
    console.print()


@cli.command()
@click.option('--count', '-n', default=20, type=int, help='Number of additional articles')
def more(count):
    """Get more articles if you want additional content."""
    console.print()
    console.print(Panel.fit(
        "[bold blue]DevDigest[/bold blue] - Fetching more articles...",
        border_style="blue"
    ))
    console.print()
    
    # Fetch more articles (skip the ones that would be in the regular digest)
    all_articles = []
    enabled_sources = config.get_enabled_sources()
    articles_per_digest = config.get_articles_per_digest()
    
    console.print("[dim]Fetching articles...[/dim]")
    
    if 'hacker_news' in enabled_sources:
        hn_fetcher = HackerNewsFetcher()
        articles = hn_fetcher.fetch(limit=(articles_per_digest + count) * 2)
        all_articles.extend(articles)
    
    if 'reddit' in enabled_sources:
        reddit_fetcher = RedditFetcher(subreddits=config.get_subreddits())
        articles = reddit_fetcher.fetch(limit=(articles_per_digest + count) * 2)
        all_articles.extend(articles)
    
    if 'blogs' in enabled_sources:
        blog_fetcher = BlogFetcher(feeds=config.get_blogs())
        articles = blog_fetcher.fetch(limit=(articles_per_digest + count) * 2)
        all_articles.extend(articles)
    
    if not all_articles:
        console.print("[red]No articles found.[/red]")
        return
    
    console.print("[dim]Analyzing content...[/dim]")
    
    # Classify and rank
    classifier = ContentClassifier()
    ranked_articles = classifier.rank_articles(all_articles)
    
    # Skip the first N articles (the ones in the regular digest)
    additional_articles = ranked_articles[articles_per_digest:articles_per_digest + count]
    
    if not additional_articles:
        console.print("[yellow]No more articles available.[/yellow]")
        return
    
    console.print()
    display_articles(additional_articles)
    console.print()
    console.print(f"[dim]Showing {len(additional_articles)} additional articles[/dim]")
    console.print()


def display_articles(articles: List):
    """Display articles in a nice format with clickable links."""
    for i, article in enumerate(articles, 1):
        # Build the content without clickable links for now
        content_parts = [
            f"[bold]{i}. {article.title}[/bold]",
            f"[dim]Source:[/dim] {article.source} | [dim]Type:[/dim] {article.content_type} | [dim]Score:[/dim] {article.interestingness_score:.1f}",
        ]
        
        if article.summary:
            content_parts.append(f"[dim]{truncate_text(article.summary, 150)}[/dim]")
        
        content_parts.append(f"[blue]{article.url}[/blue]")
        
        # Create panel
        panel_content = "\n".join(content_parts)
        console.print(Panel(panel_content, border_style="dim"))
        console.print()


@cli.command()
def config_cmd():
    """Open configuration file in your default editor."""
    config_file = config.config_file
    
    if not config_file.exists():
        config.load()  # Create default config
    
    console.print(f"[green]Opening config file:[/green] {config_file}")
    
    # Open in default editor
    if sys.platform == "win32":
        os.startfile(str(config_file))
    elif sys.platform == "darwin":
        os.system(f"open {config_file}")
    else:
        os.system(f"xdg-open {config_file}")


@cli.command()
@click.argument('status', type=click.Choice(['on', 'off']))
def notify(status):
    """Toggle daily notifications on or off."""
    enabled = status == 'on'
    config.set_notifications_enabled(enabled)
    
    if enabled:
        console.print("[green]Daily notifications enabled[/green]")
        console.print("[dim]You'll get a daily digest at the configured time[/dim]")
    else:
        console.print("[yellow]Daily notifications disabled[/yellow]")
        console.print("[dim]You can still run 'devdigest digest' manually anytime[/dim]")


@cli.command()
def sources():
    """Show currently enabled content sources."""
    enabled = config.get_enabled_sources()
    
    table = Table(title="Enabled Content Sources")
    table.add_column("Source", style="cyan")
    table.add_column("Status", style="green")
    
    all_sources = ['hacker_news', 'reddit', 'blogs']
    for source in all_sources:
        status = "[ON]" if source in enabled else "[OFF]"
        table.add_row(source.replace('_', ' ').title(), status)
    
    console.print()
    console.print(table)
    console.print("\n[dim]Edit config file to change sources: devdigest config[/dim]")
    console.print()


@cli.command()
@click.argument('number', type=int)
def view(number):
    """Open an article from the last digest by its number in your browser."""
    last_digest = load_last_digest()
    
    if not last_digest:
        console.print("[red]No digest found. Run 'devdigest digest' first.[/red]")
        return
    
    if number < 1 or number > len(last_digest):
        console.print(f"[red]Invalid number. Last digest had {len(last_digest)} articles.[/red]")
        return
    
    article = last_digest[number - 1]
    url = article['url']
    
    console.print(f"[green]Opening:[/green] {article['title']}")
    console.print(f"[dim]{url}[/dim]")
    
    if open_link(url):
        console.print("[green]Opened in browser[/green]")
    else:
        console.print(f"[yellow]Could not open automatically. URL:[/yellow] {url}")


def main():
    """Entry point for the CLI."""
    cli()


if __name__ == '__main__':
    main()
