"""
Posts Router - Verified posts feed (Fake & Real)
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

from .auth import verify_token

router = APIRouter()


# ============ Enums & Schemas ============

class VerificationStatus(str, Enum):
    FAKE = "fake"
    REAL = "real"
    PENDING = "pending"


class SeverityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class PostBase(BaseModel):
    title: str
    content: str
    source_url: Optional[str] = None
    image_url: Optional[str] = None


class VerifiedPost(BaseModel):
    id: str
    title: str
    content: str
    source_url: Optional[str]
    image_url: Optional[str]
    verification_status: VerificationStatus
    confidence_score: float
    explanation: str
    severity: SeverityLevel
    analyzed_at: datetime
    modalities_used: List[str]


class PostsResponse(BaseModel):
    posts: List[VerifiedPost]
    total: int
    page: int
    page_size: int


# ============ Mock Data ============

MOCK_POSTS = [
    VerifiedPost(
        id="post_001",
        title="Breaking: Major Climate Report Released",
        content="Scientists confirm accelerating climate change impacts...",
        source_url="https://example.com/climate-report",
        image_url=None,
        verification_status=VerificationStatus.REAL,
        confidence_score=0.94,
        explanation="Content verified against multiple authoritative sources including IPCC reports.",
        severity=SeverityLevel.LOW,
        analyzed_at=datetime.utcnow(),
        modalities_used=["text"]
    ),
    VerifiedPost(
        id="post_002",
        title="Viral Image Claims to Show Fake Event",
        content="This image has been digitally manipulated...",
        source_url="https://social.example.com/viral-post",
        image_url="https://example.com/image.jpg",
        verification_status=VerificationStatus.FAKE,
        confidence_score=0.89,
        explanation="Image metadata inconsistent. Reverse image search shows original unaltered version from 2019.",
        severity=SeverityLevel.HIGH,
        analyzed_at=datetime.utcnow(),
        modalities_used=["text", "image"]
    ),
    VerifiedPost(
        id="post_003",
        title="Health Misinformation Spreading",
        content="False claims about medical treatments...",
        source_url="https://social.example.com/health-post",
        image_url=None,
        verification_status=VerificationStatus.FAKE,
        confidence_score=0.97,
        explanation="Claims contradict peer-reviewed medical research and WHO guidelines.",
        severity=SeverityLevel.CRITICAL,
        analyzed_at=datetime.utcnow(),
        modalities_used=["text"]
    ),
]


# ============ Routes ============

@router.get("/verified", response_model=PostsResponse)
async def get_verified_posts(
    status: Optional[VerificationStatus] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
):
    """Get all verified posts (public endpoint)"""
    
    posts = MOCK_POSTS
    
    # Filter by status if provided
    if status:
        posts = [p for p in posts if p.verification_status == status]
    
    # Pagination
    start = (page - 1) * page_size
    end = start + page_size
    paginated = posts[start:end]
    
    return PostsResponse(
        posts=paginated,
        total=len(posts),
        page=page,
        page_size=page_size
    )


@router.get("/fake", response_model=PostsResponse)
async def get_fake_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
):
    """Get posts verified as FAKE"""
    
    fake_posts = [p for p in MOCK_POSTS if p.verification_status == VerificationStatus.FAKE]
    
    start = (page - 1) * page_size
    end = start + page_size
    
    return PostsResponse(
        posts=fake_posts[start:end],
        total=len(fake_posts),
        page=page,
        page_size=page_size
    )


@router.get("/real", response_model=PostsResponse)
async def get_real_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
):
    """Get posts verified as REAL"""
    
    real_posts = [p for p in MOCK_POSTS if p.verification_status == VerificationStatus.REAL]
    
    start = (page - 1) * page_size
    end = start + page_size
    
    return PostsResponse(
        posts=real_posts[start:end],
        total=len(real_posts),
        page=page,
        page_size=page_size
    )


@router.get("/{post_id}", response_model=VerifiedPost)
async def get_post_details(post_id: str):
    """Get detailed information about a specific post"""
    
    for post in MOCK_POSTS:
        if post.id == post_id:
            return post
    
    raise HTTPException(status_code=404, detail="Post not found")
