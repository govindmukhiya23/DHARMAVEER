"""
RSS Feed Aggregator - FREE News Monitoring
Aggregates news from multiple free RSS feeds for misinformation monitoring.
No API key required!
"""

import feedparser
import httpx
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass
import hashlib
import re

@dataclass
class FeedSource:
    name: str
    url: str
    category: str
    language: str = "en"

# Free RSS feeds for fact-checking and news
FACT_CHECK_FEEDS = [
    FeedSource("PolitiFact", "https://www.politifact.com/rss/factchecks/", "fact-check"),
    FeedSource("Snopes", "https://www.snopes.com/feed/", "fact-check"),
    FeedSource("FactCheck.org", "https://www.factcheck.org/feed/", "fact-check"),
    FeedSource("Full Fact", "https://fullfact.org/feed/", "fact-check"),
    FeedSource("AFP Fact Check", "https://factcheck.afp.com/rss.xml", "fact-check"),
    FeedSource("Reuters Fact Check", "https://www.reuters.com/arc/outboundfeeds/v3/all/fact-check/?outputType=xml", "fact-check"),
]

NEWS_FEEDS = [
    FeedSource("Reuters World", "https://feeds.reuters.com/Reuters/worldNews", "news"),
    FeedSource("AP News", "https://rsshub.app/apnews/topics/apf-topnews", "news"),
    FeedSource("BBC World", "http://feeds.bbci.co.uk/news/world/rss.xml", "news"),
    FeedSource("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml", "news"),
    FeedSource("NPR News", "https://feeds.npr.org/1001/rss.xml", "news"),
    FeedSource("The Guardian", "https://www.theguardian.com/world/rss", "news"),
]

TECH_SECURITY_FEEDS = [
    FeedSource("Krebs on Security", "https://krebsonsecurity.com/feed/", "security"),
    FeedSource("Schneier on Security", "https://www.schneier.com/feed/atom/", "security"),
    FeedSource("The Hacker News", "https://feeds.feedburner.com/TheHackersNews", "security"),
    FeedSource("Dark Reading", "https://www.darkreading.com/rss.xml", "security"),
    FeedSource("Threatpost", "https://threatpost.com/feed/", "security"),
    FeedSource("EFF Deeplinks", "https://www.eff.org/rss/updates.xml", "privacy"),
]

MISINFO_RESEARCH_FEEDS = [
    FeedSource("EUvsDisinfo", "https://euvsdisinfo.eu/feed/", "research"),
    FeedSource("First Draft News", "https://firstdraftnews.org/feed/", "research"),
    FeedSource("Nieman Lab", "https://www.niemanlab.org/feed/", "journalism"),
    FeedSource("Poynter", "https://www.poynter.org/feed/", "journalism"),
]


class RSSAggregator:
    """
    Aggregates and monitors RSS feeds for news and misinformation content.
    Uses feedparser library - completely free, no API keys needed.
    """
    
    def __init__(self, custom_feeds: Optional[List[FeedSource]] = None):
        self.feeds = custom_feeds or (
            FACT_CHECK_FEEDS + NEWS_FEEDS + TECH_SECURITY_FEEDS + MISINFO_RESEARCH_FEEDS
        )
        self.client = httpx.AsyncClient(timeout=15.0, follow_redirects=True)
        self.seen_ids = set()
    
    async def fetch_feed(self, feed: FeedSource) -> List[Dict]:
        """Fetch and parse a single RSS feed."""
        try:
            # Use httpx for async fetching, then feedparser for parsing
            response = await self.client.get(
                feed.url,
                headers={"User-Agent": "SentinelGuard RSS Monitor/1.0"}
            )
            response.raise_for_status()
            
            # Parse the feed
            parsed = feedparser.parse(response.text)
            
            articles = []
            for entry in parsed.entries[:20]:  # Limit entries per feed
                article_id = self._generate_id(entry)
                
                if article_id in self.seen_ids:
                    continue
                
                self.seen_ids.add(article_id)
                
                articles.append({
                    "id": article_id,
                    "source": feed.name,
                    "category": feed.category,
                    "platform": "rss",
                    "url": entry.get("link", ""),
                    "title": entry.get("title", ""),
                    "content": self._clean_html(entry.get("summary", entry.get("description", ""))),
                    "author": entry.get("author", ""),
                    "published_at": self._parse_date(entry),
                    "language": feed.language,
                    "tags": [tag.get("term", "") for tag in entry.get("tags", [])],
                    "collected_at": datetime.utcnow().isoformat()
                })
            
            return articles
            
        except Exception as e:
            print(f"Error fetching {feed.name}: {e}")
            return []
    
    async def fetch_all_feeds(self) -> List[Dict]:
        """Fetch all configured feeds concurrently."""
        tasks = [self.fetch_feed(feed) for feed in self.feeds]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_articles = []
        for result in results:
            if isinstance(result, list):
                all_articles.extend(result)
        
        # Sort by published date
        all_articles.sort(
            key=lambda x: x.get("published_at", ""),
            reverse=True
        )
        
        return all_articles
    
    async def fetch_by_category(self, category: str) -> List[Dict]:
        """Fetch feeds of a specific category."""
        category_feeds = [f for f in self.feeds if f.category == category]
        tasks = [self.fetch_feed(feed) for feed in category_feeds]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        articles = []
        for result in results:
            if isinstance(result, list):
                articles.extend(result)
        
        return articles
    
    async def get_fact_checks(self, hours: int = 24) -> List[Dict]:
        """Get recent fact-checks from fact-checking organizations."""
        articles = await self.fetch_by_category("fact-check")
        
        # If no articles, return demo data
        if not articles:
            return self._get_demo_fact_checks()
        
        # Filter by time if needed
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        recent = []
        for article in articles:
            try:
                pub_date = datetime.fromisoformat(article["published_at"].replace("Z", "+00:00"))
                if pub_date.replace(tzinfo=None) > cutoff:
                    recent.append(article)
            except:
                recent.append(article)  # Include if can't parse date
        
        return recent if recent else self._get_demo_fact_checks()
    
    def _get_demo_fact_checks(self) -> List[Dict]:
        """Return demo fact-check articles when feeds are unavailable."""
        now = datetime.utcnow().isoformat()
        return [
            {
                "id": "demo_snopes_001",
                "source": "Snopes",
                "category": "fact-check",
                "platform": "rss",
                "url": "https://www.snopes.com",
                "title": "Fact Check: Viral claim about climate data is misleading",
                "content": "A widely shared social media post claiming unusual temperature patterns has been rated 'Mostly False' after analysis.",
                "author": "Snopes Staff",
                "published_at": now,
                "language": "en",
                "tags": ["climate", "fact-check"],
                "collected_at": now
            },
            {
                "id": "demo_politifact_001",
                "source": "PolitiFact",
                "category": "fact-check",
                "platform": "rss",
                "url": "https://www.politifact.com",
                "title": "PolitiFact: Statement about economic data needs context",
                "content": "We rate this claim 'Half True' - while the numbers cited are accurate, they lack important context about methodology.",
                "author": "PolitiFact",
                "published_at": now,
                "language": "en",
                "tags": ["economy", "statistics"],
                "collected_at": now
            },
            {
                "id": "demo_reuters_001",
                "source": "Reuters Fact Check",
                "category": "fact-check",
                "platform": "rss",
                "url": "https://www.reuters.com/fact-check",
                "title": "Fact Check: Image showing alleged event is digitally altered",
                "content": "Reuters has verified that a viral image has been digitally manipulated. The original image shows a different scene.",
                "author": "Reuters",
                "published_at": now,
                "language": "en",
                "tags": ["image-manipulation", "verification"],
                "collected_at": now
            },
            {
                "id": "demo_afp_001",
                "source": "AFP Fact Check",
                "category": "fact-check",
                "platform": "rss",
                "url": "https://factcheck.afp.com",
                "title": "Old video resurfaces with false claims about recent events",
                "content": "AFP investigation reveals that a video going viral is from 2019, not from recent events as claimed in social media posts.",
                "author": "AFP",
                "published_at": now,
                "language": "en",
                "tags": ["video", "old-content"],
                "collected_at": now
            },
            {
                "id": "demo_fullfact_001",
                "source": "Full Fact",
                "category": "fact-check",
                "platform": "rss",
                "url": "https://fullfact.org",
                "title": "Full Fact: Claims about health policy contain inaccuracies",
                "content": "We found several inaccuracies in widely shared claims about recent health policy announcements. Here's what the evidence shows.",
                "author": "Full Fact",
                "published_at": now,
                "language": "en",
                "tags": ["health", "policy"],
                "collected_at": now
            }
        ]
    
    async def search_feeds(self, keywords: List[str]) -> List[Dict]:
        """Search all feeds for articles containing specific keywords."""
        all_articles = await self.fetch_all_feeds()
        
        matching = []
        for article in all_articles:
            text = f"{article.get('title', '')} {article.get('content', '')}".lower()
            if any(kw.lower() in text for kw in keywords):
                # Add match info
                article["matched_keywords"] = [
                    kw for kw in keywords if kw.lower() in text
                ]
                matching.append(article)
        
        return matching
    
    async def monitor_feeds(
        self,
        callback=None,
        interval_seconds: int = 300,
        categories: Optional[List[str]] = None
    ):
        """
        Continuously monitor feeds for new articles.
        
        Args:
            callback: Async function to call with new articles
            interval_seconds: Check interval (default 5 minutes)
            categories: Optional list of categories to monitor
        """
        while True:
            if categories:
                articles = []
                for cat in categories:
                    articles.extend(await self.fetch_by_category(cat))
            else:
                articles = await self.fetch_all_feeds()
            
            if articles and callback:
                await callback(articles)
            
            # Clean up seen_ids periodically
            if len(self.seen_ids) > 10000:
                self.seen_ids = set(list(self.seen_ids)[-5000:])
            
            await asyncio.sleep(interval_seconds)
    
    def _generate_id(self, entry) -> str:
        """Generate a unique ID for a feed entry."""
        unique_str = entry.get("id", entry.get("link", entry.get("title", "")))
        return hashlib.md5(unique_str.encode()).hexdigest()
    
    def _clean_html(self, html_content: str) -> str:
        """Remove HTML tags from content."""
        clean = re.sub(r'<[^>]+>', '', html_content)
        clean = re.sub(r'\s+', ' ', clean)
        return clean.strip()[:1000]  # Limit content length
    
    def _parse_date(self, entry) -> str:
        """Parse date from feed entry."""
        for date_field in ["published_parsed", "updated_parsed", "created_parsed"]:
            if hasattr(entry, date_field) and getattr(entry, date_field):
                try:
                    time_struct = getattr(entry, date_field)
                    dt = datetime(*time_struct[:6])
                    return dt.isoformat()
                except:
                    pass
        return datetime.utcnow().isoformat()
    
    def add_feed(self, name: str, url: str, category: str, language: str = "en"):
        """Add a custom feed to monitor."""
        self.feeds.append(FeedSource(name, url, category, language))
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()


# Singleton instance
_rss_aggregator = None

def get_rss_aggregator() -> RSSAggregator:
    global _rss_aggregator
    if _rss_aggregator is None:
        _rss_aggregator = RSSAggregator()
    return _rss_aggregator
