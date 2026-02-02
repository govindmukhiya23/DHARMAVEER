"""
Reddit Monitor using PRAW - FREE Reddit API Access
Monitors subreddits for misinformation, viral content, and suspicious posts.
Free tier: 60 requests/minute with OAuth
"""

import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Callable
import hashlib
import os

# Check if praw is available
try:
    import praw
    from praw.models import Submission, Comment
    PRAW_AVAILABLE = True
except ImportError:
    PRAW_AVAILABLE = False
    print("PRAW not installed. Install with: pip install praw")

# Subreddits relevant to misinformation monitoring
MISINFO_SUBREDDITS = [
    "news",
    "worldnews", 
    "politics",
    "technology",
    "science",
    "conspiracy",  # Often source of misinformation
    "TopMindsOfReddit",  # Tracks conspiracy content
    "Qult_Headquarters",  # Tracks QAnon misinformation
    "vaxxhappened",  # Anti-vax misinformation
    "skeptic",
]

FACT_CHECK_SUBREDDITS = [
    "factcheck",
    "IsItBullshit",
    "TrueReddit",
    "neutralnews",
    "outoftheloop",
]

MEDIA_LITERACY_SUBREDDITS = [
    "media_criticism",
    "propaganda",
    "AIfreakout",
    "deepfakes",
]


class RedditMonitor:
    """
    Monitor Reddit for misinformation and viral content.
    Uses PRAW (Python Reddit API Wrapper).
    
    Setup:
    1. Go to https://www.reddit.com/prefs/apps
    2. Create a "script" type application
    3. Note your client_id and client_secret
    4. Set environment variables or pass to constructor
    """
    
    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        user_agent: str = "SentinelGuard Misinfo Monitor v1.0"
    ):
        self.client_id = client_id or os.getenv("REDDIT_CLIENT_ID")
        self.client_secret = client_secret or os.getenv("REDDIT_CLIENT_SECRET")
        self.user_agent = user_agent
        self.reddit = None
        self.seen_ids = set()
        
        if PRAW_AVAILABLE and self.client_id and self.client_secret:
            self._init_reddit()
        else:
            print("Reddit monitor running in demo mode (no credentials)")
    
    def _init_reddit(self):
        """Initialize PRAW Reddit instance."""
        try:
            self.reddit = praw.Reddit(
                client_id=self.client_id,
                client_secret=self.client_secret,
                user_agent=self.user_agent
            )
            # Verify connection
            self.reddit.read_only = True
            print(f"Reddit API initialized successfully")
        except Exception as e:
            print(f"Failed to initialize Reddit API: {e}")
            self.reddit = None
    
    def is_available(self) -> bool:
        """Check if Reddit API is available."""
        return self.reddit is not None
    
    def get_hot_posts(
        self,
        subreddit: str,
        limit: int = 25
    ) -> List[Dict]:
        """Get hot posts from a subreddit."""
        if not self.is_available():
            return self._get_demo_posts(subreddit, limit)
        
        try:
            posts = []
            for submission in self.reddit.subreddit(subreddit).hot(limit=limit):
                posts.append(self._submission_to_dict(submission))
            return posts
        except Exception as e:
            print(f"Error fetching r/{subreddit}: {e}")
            return []
    
    def get_new_posts(
        self,
        subreddit: str,
        limit: int = 25
    ) -> List[Dict]:
        """Get new posts from a subreddit."""
        if not self.is_available():
            return self._get_demo_posts(subreddit, limit)
        
        try:
            posts = []
            for submission in self.reddit.subreddit(subreddit).new(limit=limit):
                posts.append(self._submission_to_dict(submission))
            return posts
        except Exception as e:
            print(f"Error fetching r/{subreddit}: {e}")
            return []
    
    def get_rising_posts(
        self,
        subreddit: str,
        limit: int = 25
    ) -> List[Dict]:
        """Get rising posts (potentially viral content)."""
        if not self.is_available():
            return self._get_demo_posts(subreddit, limit)
        
        try:
            posts = []
            for submission in self.reddit.subreddit(subreddit).rising(limit=limit):
                posts.append(self._submission_to_dict(submission))
            return posts
        except Exception as e:
            print(f"Error fetching r/{subreddit}: {e}")
            return []
    
    def search_posts(
        self,
        query: str,
        subreddit: Optional[str] = None,
        sort: str = "relevance",  # relevance, hot, top, new
        time_filter: str = "day",  # hour, day, week, month, year, all
        limit: int = 50
    ) -> List[Dict]:
        """Search Reddit for posts matching a query."""
        if not self.is_available():
            return self._get_demo_posts(subreddit or "all", limit, query)
        
        try:
            posts = []
            if subreddit:
                search_results = self.reddit.subreddit(subreddit).search(
                    query, sort=sort, time_filter=time_filter, limit=limit
                )
            else:
                search_results = self.reddit.subreddit("all").search(
                    query, sort=sort, time_filter=time_filter, limit=limit
                )
            
            for submission in search_results:
                posts.append(self._submission_to_dict(submission))
            
            return posts
        except Exception as e:
            print(f"Error searching Reddit: {e}")
            return []
    
    def get_misinfo_content(self, limit: int = 100) -> List[Dict]:
        """Get posts from misinformation-related subreddits."""
        all_posts = []
        
        for sub in MISINFO_SUBREDDITS[:5]:  # Limit to avoid rate limits
            posts = self.get_hot_posts(sub, limit=limit // 5)
            all_posts.extend(posts)
        
        # Sort by score (engagement)
        all_posts.sort(key=lambda x: x.get("score", 0), reverse=True)
        
        return all_posts[:limit]
    
    def get_viral_posts(
        self,
        subreddits: Optional[List[str]] = None,
        min_score: int = 1000,
        min_comments: int = 100,
        limit: int = 50
    ) -> List[Dict]:
        """Get viral posts based on engagement metrics."""
        subs = subreddits or ["all"]
        all_posts = []
        
        for sub in subs:
            posts = self.get_hot_posts(sub, limit=100)
            viral = [
                p for p in posts
                if p.get("score", 0) >= min_score or p.get("num_comments", 0) >= min_comments
            ]
            all_posts.extend(viral)
        
        # Sort by engagement
        all_posts.sort(key=lambda x: x.get("score", 0) + x.get("num_comments", 0), reverse=True)
        
        return all_posts[:limit]
    
    def analyze_post_risk(self, post: Dict) -> Dict:
        """Analyze a post for misinformation risk indicators."""
        risk_score = 0
        risk_factors = []
        
        title = post.get("title", "").lower()
        content = post.get("content", "").lower()
        text = f"{title} {content}"
        
        # Check for sensational language
        sensational_words = [
            "breaking", "shock", "exposed", "they don't want you to know",
            "cover-up", "what they're hiding", "the truth about", "wake up",
            "mainstream media won't tell you", "banned", "censored"
        ]
        found_sensational = [w for w in sensational_words if w in text]
        if found_sensational:
            risk_score += len(found_sensational) * 10
            risk_factors.append(f"Sensational language: {', '.join(found_sensational)}")
        
        # Check for conspiracy indicators
        conspiracy_words = [
            "conspiracy", "illuminati", "new world order", "deep state",
            "plandemic", "false flag", "controlled opposition", "psyop"
        ]
        found_conspiracy = [w for w in conspiracy_words if w in text]
        if found_conspiracy:
            risk_score += len(found_conspiracy) * 20
            risk_factors.append(f"Conspiracy indicators: {', '.join(found_conspiracy)}")
        
        # Check for health misinformation indicators
        health_misinfo = [
            "miracle cure", "doctors don't want", "big pharma", "natural cure they hide",
            "vaccines cause", "5g causes", "detox"
        ]
        found_health = [w for w in health_misinfo if w in text]
        if found_health:
            risk_score += len(found_health) * 25
            risk_factors.append(f"Health misinformation: {', '.join(found_health)}")
        
        # Subreddit reputation
        high_risk_subs = ["conspiracy", "nonewnormal", "debateachristian"]
        if post.get("subreddit", "").lower() in high_risk_subs:
            risk_score += 15
            risk_factors.append(f"High-risk subreddit: r/{post.get('subreddit')}")
        
        # Low karma author
        if post.get("author_karma", 0) < 100:
            risk_score += 10
            risk_factors.append("New or low-karma author")
        
        # Ratio of upvotes to comments (controversial content)
        if post.get("num_comments", 0) > 0:
            ratio = post.get("score", 0) / post.get("num_comments", 1)
            if ratio < 2:  # More comments than upvotes = controversial
                risk_score += 10
                risk_factors.append("High controversy ratio")
        
        # Cap risk score at 100
        risk_score = min(risk_score, 100)
        
        return {
            "post_id": post.get("id"),
            "risk_score": risk_score,
            "risk_level": "high" if risk_score >= 50 else "medium" if risk_score >= 25 else "low",
            "risk_factors": risk_factors,
            "analyzed_at": datetime.utcnow().isoformat()
        }
    
    def _submission_to_dict(self, submission) -> Dict:
        """Convert PRAW Submission to dictionary."""
        return {
            "id": f"reddit_{submission.id}",
            "source": "Reddit",
            "platform": "reddit",
            "subreddit": submission.subreddit.display_name,
            "url": f"https://reddit.com{submission.permalink}",
            "title": submission.title,
            "content": submission.selftext[:2000] if submission.selftext else "",
            "author": str(submission.author) if submission.author else "[deleted]",
            "author_karma": submission.author.link_karma if submission.author else 0,
            "score": submission.score,
            "upvote_ratio": submission.upvote_ratio,
            "num_comments": submission.num_comments,
            "is_video": submission.is_video,
            "is_self": submission.is_self,
            "over_18": submission.over_18,
            "spoiler": submission.spoiler,
            "link_url": submission.url if not submission.is_self else None,
            "thumbnail": submission.thumbnail if submission.thumbnail not in ["self", "default", "nsfw"] else None,
            "created_utc": datetime.fromtimestamp(submission.created_utc).isoformat(),
            "collected_at": datetime.utcnow().isoformat()
        }
    
    def _get_demo_posts(self, subreddit: str, limit: int, query: str = None) -> List[Dict]:
        """Return demo posts when Reddit API is not available."""
        demo_posts = [
            {
                "id": "reddit_demo_1",
                "source": "Reddit",
                "platform": "reddit",
                "subreddit": "health",
                "url": "https://reddit.com/r/health/comments/factcheck1",
                "title": "[Fact Check] FDA debunks viral claim about vitamin supplements curing diseases",
                "content": "The FDA has issued a statement clarifying that no dietary supplements can cure, treat, or prevent any disease. This comes after viral posts claimed otherwise. Always consult healthcare professionals.",
                "author": "health_moderator",
                "author_karma": 45000,
                "score": 8234,
                "upvote_ratio": 0.96,
                "num_comments": 892,
                "is_video": False,
                "is_self": True,
                "over_18": False,
                "spoiler": False,
                "link_url": None,
                "thumbnail": None,
                "created_utc": datetime.utcnow().isoformat(),
                "collected_at": datetime.utcnow().isoformat()
            },
            {
                "id": "reddit_demo_2",
                "source": "Reddit",
                "platform": "reddit",
                "subreddit": "vaxxhappened",
                "url": "https://reddit.com/r/vaxxhappened/comments/misinfo1",
                "title": "Anti-vax Facebook group spreading dangerous measles misinformation",
                "content": "A Facebook group with 50k members is telling parents that measles is 'harmless' and vaccines are 'poison'. CDC confirms measles can cause serious complications. Reporting to platform.",
                "author": "vax_facts_checker",
                "author_karma": 28000,
                "score": 4521,
                "upvote_ratio": 0.92,
                "num_comments": 687,
                "is_video": False,
                "is_self": True,
                "over_18": False,
                "spoiler": False,
                "link_url": None,
                "thumbnail": None,
                "created_utc": datetime.utcnow().isoformat(),
                "collected_at": datetime.utcnow().isoformat()
            },
            {
                "id": "reddit_demo_3",
                "source": "Reddit",
                "platform": "reddit", 
                "subreddit": "skeptic",
                "url": "https://reddit.com/r/skeptic/comments/debunk1",
                "title": "WHO responds to false claims about drinking hot water preventing infections",
                "content": "The World Health Organization has addressed viral WhatsApp messages claiming that drinking hot water can prevent viral infections. WHO confirms: 'There is no evidence that hot water prevents any infection.'",
                "author": "science_skeptic",
                "author_karma": 67000,
                "score": 6892,
                "upvote_ratio": 0.94,
                "num_comments": 1456,
                "is_video": False,
                "is_self": True,
                "over_18": False,
                "spoiler": False,
                "link_url": None,
                "thumbnail": None,
                "created_utc": datetime.utcnow().isoformat(),
                "collected_at": datetime.utcnow().isoformat()
            },
            {
                "id": "reddit_demo_4",
                "source": "Reddit",
                "platform": "reddit",
                "subreddit": "medicine",
                "url": "https://reddit.com/r/medicine/comments/alert1",
                "title": "Medical professionals warn: TikTok 'health hacks' can be dangerous",
                "content": "Doctors are raising alarms about dangerous 'health hacks' going viral on TikTok, including DIY dental procedures and unproven weight loss methods. Several have resulted in ER visits.",
                "author": "med_professional",
                "author_karma": 89000,
                "score": 12453,
                "upvote_ratio": 0.97,
                "num_comments": 2341,
                "is_video": False,
                "is_self": True,
                "over_18": False,
                "spoiler": False,
                "link_url": None,
                "thumbnail": None,
                "created_utc": datetime.utcnow().isoformat(),
                "collected_at": datetime.utcnow().isoformat()
            }
        ]
        
        return demo_posts[:limit]


# Singleton instance
_reddit_monitor = None

def get_reddit_monitor() -> RedditMonitor:
    global _reddit_monitor
    if _reddit_monitor is None:
        _reddit_monitor = RedditMonitor()
    return _reddit_monitor
