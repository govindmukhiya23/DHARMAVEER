"""
Monitoring API Router
Exposes all monitoring services as REST endpoints
"""

from fastapi import APIRouter, HTTPException, Query, BackgroundTasks
from typing import List, Optional, Dict
from pydantic import BaseModel, HttpUrl
from datetime import datetime

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])

# Import services
from services.gdelt_monitor import get_gdelt_monitor
from services.rss_aggregator import get_rss_aggregator
from services.reddit_monitor import get_reddit_monitor
from services.url_threat_checker import get_url_checker
from services.fake_news_classifier import get_classifier
from services.scheduler import get_scheduler

# ============================================
# PYDANTIC MODELS
# ============================================

class URLCheckRequest(BaseModel):
    url: str
    
class BulkURLCheckRequest(BaseModel):
    urls: List[str]

class ClassifyRequest(BaseModel):
    text: str
    title: Optional[str] = None
    source_url: Optional[str] = None
    author: Optional[str] = None

class SearchRequest(BaseModel):
    keywords: List[str]
    sources: Optional[List[str]] = None  # gdelt, rss, reddit

# ============================================
# GDELT ENDPOINTS
# ============================================

@router.get("/gdelt/news")
async def get_gdelt_news(
    query: str = Query(default="misinformation OR disinformation", description="Search query"),
    timespan: str = Query(default="24h", description="Time range: 1h, 24h, 7d"),
    max_records: int = Query(default=25, le=100, description="Max articles to return")
):
    """
    Search GDELT for news articles.
    FREE - No API key required!
    """
    gdelt = get_gdelt_monitor()
    try:
        result = await gdelt.search_news(
            query=query,
            timespan=timespan,
            max_records=max_records
        )
        return {
            "source": "GDELT",
            "query": query,
            "timespan": timespan,
            "count": len(result.get("articles", [])),
            "articles": result.get("articles", [])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/gdelt/misinfo")
async def get_misinfo_news(
    timespan: str = Query(default="24h"),
    max_records: int = Query(default=50, le=100)
):
    """
    Get news articles related to misinformation/disinformation.
    Automatically searches for misinfo-related keywords.
    """
    gdelt = get_gdelt_monitor()
    try:
        articles = await gdelt.get_misinfo_news(timespan=timespan, max_records=max_records)
        
        # Classify each article
        classifier = get_classifier()
        for article in articles:
            result = classifier.classify(
                text=article.get("content", ""),
                title=article.get("title", ""),
                source_url=article.get("url", "")
            )
            article["classification"] = {
                "fake_score": result.fake_score,
                "credibility_score": result.credibility_score,
                "risk_level": result.risk_level,
                "is_likely_fake": result.is_likely_fake,
                "indicators": result.indicators[:3]  # Top 3 indicators
            }
        
        return {
            "source": "GDELT",
            "topic": "misinformation",
            "timespan": timespan,
            "count": len(articles),
            "articles": articles
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/gdelt/trending")
async def get_trending_themes(timespan: str = Query(default="24h")):
    """Get trending themes from global news."""
    gdelt = get_gdelt_monitor()
    try:
        themes = await gdelt.get_trending_themes(timespan=timespan)
        return {
            "source": "GDELT",
            "timespan": timespan,
            "themes": themes
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# RSS FEED ENDPOINTS
# ============================================

@router.get("/rss/all")
async def get_all_feeds():
    """
    Fetch articles from all configured RSS feeds.
    Includes fact-checkers, news, security, and research sources.
    """
    rss = get_rss_aggregator()
    try:
        articles = await rss.fetch_all_feeds()
        return {
            "source": "RSS Aggregator",
            "count": len(articles),
            "articles": articles[:50]  # Limit response size
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/rss/fact-checks")
async def get_fact_checks(hours: int = Query(default=24, le=168)):
    """
    Get recent fact-checks from major fact-checking organizations.
    Sources: PolitiFact, Snopes, FactCheck.org, AFP, Reuters, Full Fact
    """
    rss = get_rss_aggregator()
    try:
        articles = await rss.get_fact_checks(hours=hours)
        return {
            "source": "Fact-Checkers",
            "hours": hours,
            "count": len(articles),
            "articles": articles
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/rss/category/{category}")
async def get_feeds_by_category(category: str):
    """
    Get feeds by category.
    Categories: fact-check, news, security, privacy, research, journalism
    """
    rss = get_rss_aggregator()
    try:
        articles = await rss.fetch_by_category(category)
        return {
            "source": "RSS",
            "category": category,
            "count": len(articles),
            "articles": articles
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/rss/search")
async def search_rss_feeds(request: SearchRequest):
    """Search RSS feeds for specific keywords."""
    rss = get_rss_aggregator()
    try:
        articles = await rss.search_feeds(request.keywords)
        return {
            "source": "RSS",
            "keywords": request.keywords,
            "count": len(articles),
            "articles": articles
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# REDDIT ENDPOINTS
# ============================================

@router.get("/reddit/misinfo")
async def get_reddit_misinfo(limit: int = Query(default=50, le=100)):
    """
    Get posts from misinformation-related subreddits.
    Includes risk analysis for each post.
    """
    reddit = get_reddit_monitor()
    try:
        posts = reddit.get_misinfo_content(limit=limit)
        
        # Add risk analysis
        for post in posts:
            analysis = reddit.analyze_post_risk(post)
            post["risk_analysis"] = analysis
        
        return {
            "source": "Reddit",
            "count": len(posts),
            "posts": posts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reddit/viral")
async def get_viral_posts(
    min_score: int = Query(default=1000),
    min_comments: int = Query(default=100),
    limit: int = Query(default=25, le=50)
):
    """Get viral/trending posts that might need monitoring."""
    reddit = get_reddit_monitor()
    try:
        posts = reddit.get_viral_posts(
            min_score=min_score,
            min_comments=min_comments,
            limit=limit
        )
        return {
            "source": "Reddit",
            "count": len(posts),
            "posts": posts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reddit/search")
async def search_reddit(
    query: str,
    subreddit: Optional[str] = None,
    time_filter: str = Query(default="day", description="hour, day, week, month"),
    limit: int = Query(default=25, le=50)
):
    """Search Reddit for specific content."""
    reddit = get_reddit_monitor()
    try:
        posts = reddit.search_posts(
            query=query,
            subreddit=subreddit,
            time_filter=time_filter,
            limit=limit
        )
        return {
            "source": "Reddit",
            "query": query,
            "count": len(posts),
            "posts": posts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reddit/subreddit/{subreddit}")
async def get_subreddit_posts(
    subreddit: str,
    sort: str = Query(default="hot", description="hot, new, rising"),
    limit: int = Query(default=25, le=50)
):
    """Get posts from a specific subreddit."""
    reddit = get_reddit_monitor()
    try:
        if sort == "new":
            posts = reddit.get_new_posts(subreddit, limit)
        elif sort == "rising":
            posts = reddit.get_rising_posts(subreddit, limit)
        else:
            posts = reddit.get_hot_posts(subreddit, limit)
        
        return {
            "source": "Reddit",
            "subreddit": subreddit,
            "sort": sort,
            "count": len(posts),
            "posts": posts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# URL THREAT CHECK ENDPOINTS
# ============================================

@router.post("/url/check")
async def check_url(request: URLCheckRequest):
    """
    Check a URL against multiple threat intelligence sources.
    FREE sources: URLhaus, PhishTank, domain analysis
    """
    checker = get_url_checker()
    try:
        result = await checker.check_url(request.url)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/url/bulk-check")
async def bulk_check_urls(request: BulkURLCheckRequest):
    """Check multiple URLs concurrently."""
    if len(request.urls) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 URLs per request")
    
    checker = get_url_checker()
    try:
        results = await checker.bulk_check_urls(request.urls)
        return {
            "count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# CONTENT CLASSIFICATION ENDPOINTS
# ============================================

@router.post("/classify")
async def classify_content(request: ClassifyRequest):
    """
    Classify content for potential misinformation.
    Uses linguistic analysis, source checking, and pattern detection.
    """
    classifier = get_classifier()
    try:
        result = classifier.classify(
            text=request.text,
            title=request.title,
            source_url=request.source_url,
            author=request.author
        )
        return {
            "is_likely_fake": result.is_likely_fake,
            "confidence": result.confidence,
            "fake_score": result.fake_score,
            "credibility_score": result.credibility_score,
            "risk_level": result.risk_level,
            "indicators": result.indicators,
            "linguistic_analysis": result.linguistic_analysis,
            "source_analysis": result.source_analysis,
            "recommendations": result.recommendations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# SCHEDULER / STATUS ENDPOINTS
# ============================================

@router.get("/status")
async def get_monitoring_status():
    """Get status of all monitoring services."""
    scheduler = get_scheduler()
    
    # Check service availability
    reddit = get_reddit_monitor()
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "gdelt": {"status": "active", "description": "Global news monitoring"},
            "rss": {"status": "active", "description": "RSS feed aggregation"},
            "reddit": {
                "status": "active" if reddit.is_available() else "demo",
                "description": "Reddit monitoring"
            },
            "url_checker": {"status": "active", "description": "URL threat checking"},
            "classifier": {"status": "active", "description": "Content classification"}
        },
        "scheduler": scheduler.get_status()
    }

@router.get("/collected-data/{category}")
async def get_collected_data(
    category: str,
    limit: int = Query(default=50, le=200)
):
    """
    Get data collected by background monitoring tasks.
    Categories: gdelt_articles, rss_articles, reddit_posts, alerts, analyzed_content
    """
    scheduler = get_scheduler()
    data = scheduler.get_collected_data(category, limit)
    return {
        "category": category,
        "count": len(data),
        "data": data
    }

# ============================================
# UNIFIED SEARCH
# ============================================

@router.post("/search")
async def unified_search(request: SearchRequest):
    """
    Search across all monitoring sources.
    Returns combined results from GDELT, RSS, and Reddit.
    """
    results = {
        "keywords": request.keywords,
        "sources": [],
        "total_count": 0,
        "results": {}
    }
    
    sources = request.sources or ["gdelt", "rss", "reddit"]
    
    try:
        # GDELT search
        if "gdelt" in sources:
            gdelt = get_gdelt_monitor()
            query = " OR ".join(request.keywords)
            gdelt_result = await gdelt.search_news(query=query, max_records=20)
            articles = gdelt_result.get("articles", [])
            results["results"]["gdelt"] = articles
            results["total_count"] += len(articles)
            results["sources"].append("gdelt")
        
        # RSS search
        if "rss" in sources:
            rss = get_rss_aggregator()
            rss_articles = await rss.search_feeds(request.keywords)
            results["results"]["rss"] = rss_articles[:20]
            results["total_count"] += len(rss_articles[:20])
            results["sources"].append("rss")
        
        # Reddit search
        if "reddit" in sources:
            reddit = get_reddit_monitor()
            query = " ".join(request.keywords)
            reddit_posts = reddit.search_posts(query=query, limit=20)
            results["results"]["reddit"] = reddit_posts
            results["total_count"] += len(reddit_posts)
            results["sources"].append("reddit")
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================
# DASHBOARD DATA
# ============================================

@router.get("/dashboard")
async def get_dashboard_data():
    """
    Get aggregated data for the monitoring dashboard.
    Combines data from all sources.
    """
    try:
        gdelt = get_gdelt_monitor()
        rss = get_rss_aggregator()
        reddit = get_reddit_monitor()
        classifier = get_classifier()
        
        # Fetch data concurrently where possible
        import asyncio
        
        gdelt_task = gdelt.get_misinfo_news(timespan="24h", max_records=10)
        rss_task = rss.get_fact_checks(hours=24)
        
        gdelt_articles, rss_articles = await asyncio.gather(
            gdelt_task, rss_task
        )
        
        # Reddit (sync)
        reddit_posts = reddit.get_misinfo_content(limit=10)
        
        # Classify and get stats
        high_risk_count = 0
        for article in gdelt_articles:
            result = classifier.classify(
                text=article.get("content", ""),
                title=article.get("title", "")
            )
            article["risk_level"] = result.risk_level
            if result.risk_level in ["high", "critical"]:
                high_risk_count += 1
        
        # Analyze Reddit posts
        for post in reddit_posts:
            analysis = reddit.analyze_post_risk(post)
            post["risk_analysis"] = analysis
            if analysis["risk_level"] == "high":
                high_risk_count += 1
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "summary": {
                "total_articles_monitored": len(gdelt_articles) + len(rss_articles) + len(reddit_posts),
                "high_risk_alerts": high_risk_count,
                "fact_checks_today": len(rss_articles),
                "sources_active": 3
            },
            "recent_news": gdelt_articles[:5],
            "recent_fact_checks": rss_articles[:5],
            "reddit_trending": reddit_posts[:5],
            "high_risk_items": [
                a for a in gdelt_articles if a.get("risk_level") in ["high", "critical"]
            ][:5]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
