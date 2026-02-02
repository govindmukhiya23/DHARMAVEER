"""
Database Service - Supabase integration
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from config import settings


class DatabaseService:
    """
    Database service for Supabase operations.
    Handles CRUD operations for all entities.
    """
    
    def __init__(self):
        self.supabase_url = settings.SUPABASE_URL
        self.supabase_key = settings.SUPABASE_KEY
        self._client = None
    
    def _get_client(self):
        """Initialize and return Supabase client"""
        if self._client is None:
            if self.supabase_url and self.supabase_key:
                from supabase import create_client
                self._client = create_client(self.supabase_url, self.supabase_key)
        return self._client
    
    # ============ Users ============
    
    async def create_user(self, email: str, password_hash: str, name: str, role: str = "user") -> Dict:
        """Create a new user"""
        client = self._get_client()
        if not client:
            return {"id": "mock_user_id", "email": email, "name": name, "role": role}
        
        data = {
            "email": email,
            "password_hash": password_hash,
            "name": name,
            "role": role,
            "created_at": datetime.utcnow().isoformat()
        }
        
        result = client.table("users").insert(data).execute()
        return result.data[0] if result.data else None
    
    async def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        client = self._get_client()
        if not client:
            return None
        
        result = client.table("users").select("*").eq("email", email).single().execute()
        return result.data
    
    async def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        client = self._get_client()
        if not client:
            return None
        
        result = client.table("users").select("*").eq("id", user_id).single().execute()
        return result.data
    
    # ============ Posts ============
    
    async def create_post(self, post_data: Dict) -> Dict:
        """Create a new post"""
        client = self._get_client()
        if not client:
            return {"id": "mock_post_id", **post_data}
        
        post_data["created_at"] = datetime.utcnow().isoformat()
        result = client.table("posts").insert(post_data).execute()
        return result.data[0] if result.data else None
    
    async def get_verified_posts(
        self, 
        status: Optional[str] = None,
        limit: int = 10,
        offset: int = 0
    ) -> List[Dict]:
        """Get verified posts with optional filtering"""
        client = self._get_client()
        if not client:
            return []
        
        query = client.table("verified_posts").select("*")
        
        if status:
            query = query.eq("verification_status", status)
        
        result = query.range(offset, offset + limit - 1).order("analyzed_at", desc=True).execute()
        return result.data or []
    
    async def get_post_by_id(self, post_id: str) -> Optional[Dict]:
        """Get post by ID"""
        client = self._get_client()
        if not client:
            return None
        
        result = client.table("posts").select("*").eq("id", post_id).single().execute()
        return result.data
    
    # ============ Analysis Results ============
    
    async def save_analysis_result(self, analysis_data: Dict) -> Dict:
        """Save analysis result"""
        client = self._get_client()
        if not client:
            return {"id": "mock_analysis_id", **analysis_data}
        
        analysis_data["created_at"] = datetime.utcnow().isoformat()
        result = client.table("analysis_results").insert(analysis_data).execute()
        return result.data[0] if result.data else None
    
    # ============ Alerts ============
    
    async def create_alert(self, alert_data: Dict) -> Dict:
        """Create a new alert"""
        client = self._get_client()
        if not client:
            return {"id": "mock_alert_id", **alert_data}
        
        alert_data["created_at"] = datetime.utcnow().isoformat()
        alert_data["updated_at"] = datetime.utcnow().isoformat()
        result = client.table("alerts").insert(alert_data).execute()
        return result.data[0] if result.data else None
    
    async def get_alerts(
        self,
        severity: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Dict]:
        """Get alerts with optional filtering"""
        client = self._get_client()
        if not client:
            return []
        
        query = client.table("alerts").select("*")
        
        if severity:
            query = query.eq("severity", severity)
        if status:
            query = query.eq("status", status)
        
        result = query.order("created_at", desc=True).execute()
        return result.data or []
    
    async def update_alert(self, alert_id: str, update_data: Dict) -> Dict:
        """Update an alert"""
        client = self._get_client()
        if not client:
            return {"id": alert_id, **update_data}
        
        update_data["updated_at"] = datetime.utcnow().isoformat()
        result = client.table("alerts").update(update_data).eq("id", alert_id).execute()
        return result.data[0] if result.data else None
    
    # ============ Campaigns ============
    
    async def get_campaigns(self, status: Optional[str] = None) -> List[Dict]:
        """Get campaigns with optional filtering"""
        client = self._get_client()
        if not client:
            return []
        
        query = client.table("campaigns").select("*")
        
        if status:
            query = query.eq("status", status)
        
        result = query.order("first_detected", desc=True).execute()
        return result.data or []
    
    async def get_campaign_by_id(self, campaign_id: str) -> Optional[Dict]:
        """Get campaign by ID"""
        client = self._get_client()
        if not client:
            return None
        
        result = client.table("campaigns").select("*").eq("id", campaign_id).single().execute()
        return result.data
