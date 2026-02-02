"""
Campaigns Router - Disinformation campaign tracking
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

from .auth import verify_token

router = APIRouter()


# ============ Schemas ============

class PropagationNode(BaseModel):
    id: str
    platform: str
    url: str
    timestamp: datetime
    reach: int
    is_origin: bool


class CampaignPost(BaseModel):
    post_id: str
    title: str
    platform: str
    url: str
    detected_at: datetime
    confidence: float


class Campaign(BaseModel):
    id: str
    name: str
    description: str
    status: str  # active, contained, resolved
    origin_detected: bool
    origin_platform: Optional[str]
    origin_url: Optional[str]
    first_detected: datetime
    last_activity: datetime
    total_posts: int
    estimated_reach: int
    severity: str
    related_posts: List[CampaignPost]
    propagation_graph: List[PropagationNode]


class CampaignsResponse(BaseModel):
    campaigns: List[Campaign]
    total: int
    active_count: int


# ============ Mock Data ============

MOCK_CAMPAIGNS = [
    Campaign(
        id="campaign_001",
        name="Health Misinformation Wave",
        description="Coordinated campaign spreading false medical claims across multiple platforms",
        status="active",
        origin_detected=True,
        origin_platform="Twitter",
        origin_url="https://twitter.com/example/status/123",
        first_detected=datetime(2026, 2, 1, 10, 30),
        last_activity=datetime.utcnow(),
        total_posts=47,
        estimated_reach=250000,
        severity="critical",
        related_posts=[
            CampaignPost(
                post_id="post_003",
                title="False health claims",
                platform="Twitter",
                url="https://twitter.com/example/123",
                detected_at=datetime.utcnow(),
                confidence=0.97
            ),
            CampaignPost(
                post_id="post_005",
                title="Reposted health misinformation",
                platform="Facebook",
                url="https://facebook.com/example/456",
                detected_at=datetime.utcnow(),
                confidence=0.92
            ),
        ],
        propagation_graph=[
            PropagationNode(
                id="node_001",
                platform="Twitter",
                url="https://twitter.com/origin/123",
                timestamp=datetime(2026, 2, 1, 10, 30),
                reach=5000,
                is_origin=True
            ),
            PropagationNode(
                id="node_002",
                platform="Facebook",
                url="https://facebook.com/share/456",
                timestamp=datetime(2026, 2, 1, 12, 45),
                reach=25000,
                is_origin=False
            ),
            PropagationNode(
                id="node_003",
                platform="Reddit",
                url="https://reddit.com/r/example/789",
                timestamp=datetime(2026, 2, 1, 14, 20),
                reach=100000,
                is_origin=False
            ),
        ]
    ),
    Campaign(
        id="campaign_002",
        name="Political Image Manipulation",
        description="Deepfake images being used to spread political misinformation",
        status="investigating",
        origin_detected=False,
        origin_platform=None,
        origin_url=None,
        first_detected=datetime(2026, 2, 2, 8, 0),
        last_activity=datetime.utcnow(),
        total_posts=12,
        estimated_reach=75000,
        severity="high",
        related_posts=[
            CampaignPost(
                post_id="post_002",
                title="Manipulated political image",
                platform="Instagram",
                url="https://instagram.com/p/abc123",
                detected_at=datetime.utcnow(),
                confidence=0.89
            ),
        ],
        propagation_graph=[
            PropagationNode(
                id="node_004",
                platform="Instagram",
                url="https://instagram.com/p/abc123",
                timestamp=datetime(2026, 2, 2, 8, 0),
                reach=10000,
                is_origin=False
            ),
            PropagationNode(
                id="node_005",
                platform="Twitter",
                url="https://twitter.com/share/xyz",
                timestamp=datetime(2026, 2, 2, 9, 30),
                reach=50000,
                is_origin=False
            ),
        ]
    ),
]


# ============ Routes ============

@router.get("", response_model=CampaignsResponse)
async def get_campaigns(
    status: Optional[str] = None,
    token_data: dict = Depends(verify_token)
):
    """Get all tracked campaigns (Officer only)"""
    
    if token_data.get("role") not in ["officer", "admin"]:
        raise HTTPException(status_code=403, detail="Officers only")
    
    campaigns = MOCK_CAMPAIGNS
    
    if status:
        campaigns = [c for c in campaigns if c.status == status]
    
    active = len([c for c in MOCK_CAMPAIGNS if c.status == "active"])
    
    return CampaignsResponse(
        campaigns=campaigns,
        total=len(campaigns),
        active_count=active
    )


@router.get("/{campaign_id}", response_model=Campaign)
async def get_campaign(
    campaign_id: str,
    token_data: dict = Depends(verify_token)
):
    """Get detailed campaign information with propagation graph"""
    
    if token_data.get("role") not in ["officer", "admin"]:
        raise HTTPException(status_code=403, detail="Officers only")
    
    for campaign in MOCK_CAMPAIGNS:
        if campaign.id == campaign_id:
            return campaign
    
    raise HTTPException(status_code=404, detail="Campaign not found")


@router.get("/{campaign_id}/graph")
async def get_campaign_graph(
    campaign_id: str,
    token_data: dict = Depends(verify_token)
):
    """Get propagation graph data for visualization"""
    
    if token_data.get("role") not in ["officer", "admin"]:
        raise HTTPException(status_code=403, detail="Officers only")
    
    for campaign in MOCK_CAMPAIGNS:
        if campaign.id == campaign_id:
            # Format for D3.js / graph visualization
            nodes = [
                {
                    "id": node.id,
                    "platform": node.platform,
                    "reach": node.reach,
                    "is_origin": node.is_origin,
                    "timestamp": node.timestamp.isoformat()
                }
                for node in campaign.propagation_graph
            ]
            
            # Create edges (simple chain for demo)
            edges = []
            sorted_nodes = sorted(campaign.propagation_graph, key=lambda x: x.timestamp)
            for i in range(len(sorted_nodes) - 1):
                edges.append({
                    "source": sorted_nodes[i].id,
                    "target": sorted_nodes[i + 1].id
                })
            
            return {
                "campaign_id": campaign_id,
                "nodes": nodes,
                "edges": edges,
                "origin": next((n.id for n in campaign.propagation_graph if n.is_origin), None)
            }
    
    raise HTTPException(status_code=404, detail="Campaign not found")
