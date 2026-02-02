"""
Alerts Router - Real-time alerts for officers
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

from .auth import verify_token

router = APIRouter()


# ============ Enums & Schemas ============

class AlertSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertStatus(str, Enum):
    NEW = "new"
    ACKNOWLEDGED = "acknowledged"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


class Alert(BaseModel):
    id: str
    title: str
    description: str
    severity: AlertSeverity
    status: AlertStatus
    post_id: str
    confidence_score: float
    source_url: Optional[str]
    campaign_id: Optional[str]
    created_at: datetime
    updated_at: datetime
    assigned_to: Optional[str]


class AlertsResponse(BaseModel):
    alerts: List[Alert]
    total: int
    unread_count: int


class AlertUpdate(BaseModel):
    status: Optional[AlertStatus] = None
    assigned_to: Optional[str] = None
    notes: Optional[str] = None


# ============ Mock Data ============

MOCK_ALERTS = [
    Alert(
        id="alert_001",
        title="Critical: Viral Disinformation Campaign Detected",
        description="High-confidence fake content spreading rapidly across multiple platforms",
        severity=AlertSeverity.CRITICAL,
        status=AlertStatus.NEW,
        post_id="post_003",
        confidence_score=0.97,
        source_url="https://social.example.com/viral-post",
        campaign_id="campaign_001",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        assigned_to=None
    ),
    Alert(
        id="alert_002",
        title="High: Manipulated Image Identified",
        description="Deepfake image detected with political implications",
        severity=AlertSeverity.HIGH,
        status=AlertStatus.ACKNOWLEDGED,
        post_id="post_002",
        confidence_score=0.89,
        source_url="https://example.com/image-post",
        campaign_id=None,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        assigned_to="officer_001"
    ),
    Alert(
        id="alert_003",
        title="Medium: Suspicious Content Pattern",
        description="Multiple related posts detected with coordinated timing",
        severity=AlertSeverity.MEDIUM,
        status=AlertStatus.INVESTIGATING,
        post_id="post_004",
        confidence_score=0.72,
        source_url=None,
        campaign_id="campaign_002",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        assigned_to="officer_002"
    ),
]


# ============ Routes ============

@router.get("", response_model=AlertsResponse)
async def get_alerts(
    severity: Optional[AlertSeverity] = None,
    status: Optional[AlertStatus] = None,
    token_data: dict = Depends(verify_token)
):
    """Get all alerts (Officer only)"""
    
    # Check role
    if token_data.get("role") not in ["officer", "admin"]:
        raise HTTPException(status_code=403, detail="Officers only")
    
    alerts = MOCK_ALERTS
    
    # Filter by severity
    if severity:
        alerts = [a for a in alerts if a.severity == severity]
    
    # Filter by status
    if status:
        alerts = [a for a in alerts if a.status == status]
    
    unread = len([a for a in MOCK_ALERTS if a.status == AlertStatus.NEW])
    
    return AlertsResponse(
        alerts=alerts,
        total=len(alerts),
        unread_count=unread
    )


@router.get("/{alert_id}", response_model=Alert)
async def get_alert(
    alert_id: str,
    token_data: dict = Depends(verify_token)
):
    """Get specific alert details"""
    
    if token_data.get("role") not in ["officer", "admin"]:
        raise HTTPException(status_code=403, detail="Officers only")
    
    for alert in MOCK_ALERTS:
        if alert.id == alert_id:
            return alert
    
    raise HTTPException(status_code=404, detail="Alert not found")


@router.patch("/{alert_id}", response_model=Alert)
async def update_alert(
    alert_id: str,
    update: AlertUpdate,
    token_data: dict = Depends(verify_token)
):
    """Update alert status/assignment"""
    
    if token_data.get("role") not in ["officer", "admin"]:
        raise HTTPException(status_code=403, detail="Officers only")
    
    for alert in MOCK_ALERTS:
        if alert.id == alert_id:
            if update.status:
                alert.status = update.status
            if update.assigned_to:
                alert.assigned_to = update.assigned_to
            alert.updated_at = datetime.utcnow()
            return alert
    
    raise HTTPException(status_code=404, detail="Alert not found")


@router.post("/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: str,
    token_data: dict = Depends(verify_token)
):
    """Quick acknowledge an alert"""
    
    if token_data.get("role") not in ["officer", "admin"]:
        raise HTTPException(status_code=403, detail="Officers only")
    
    for alert in MOCK_ALERTS:
        if alert.id == alert_id:
            alert.status = AlertStatus.ACKNOWLEDGED
            alert.assigned_to = token_data["sub"]
            alert.updated_at = datetime.utcnow()
            return {"message": "Alert acknowledged", "alert_id": alert_id}
    
    raise HTTPException(status_code=404, detail="Alert not found")
