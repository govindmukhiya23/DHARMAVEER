"""
Supabase Client Configuration
Handles database operations and authentication
Uses mock data when Supabase is not configured
"""

from config import settings
from typing import Optional

# Try to import supabase, use mock if not available
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    Client = None

# Global Supabase client instance
_supabase_client = None


def get_supabase_client():
    """Get or create Supabase client instance"""
    global _supabase_client
    
    if not SUPABASE_AVAILABLE:
        return None
    
    if _supabase_client is None:
        if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
            return None
        
        try:
            _supabase_client = create_client(
                settings.SUPABASE_URL,
                settings.SUPABASE_KEY
            )
        except Exception as e:
            print(f"Supabase connection failed: {e}")
            return None
    
    return _supabase_client


class SupabaseAuth:
    """Supabase Authentication wrapper with mock fallback"""
    
    def __init__(self):
        self.client = get_supabase_client()
        self.mock_mode = self.client is None
    
    async def sign_up(self, email: str, password: str, user_metadata: dict = None):
        if self.mock_mode:
            return MockAuthResponse(email, user_metadata)
        return self.client.auth.sign_up({
            "email": email,
            "password": password,
            "options": {"data": user_metadata or {}}
        })
    
    async def sign_in(self, email: str, password: str):
        if self.mock_mode:
            return MockAuthResponse(email, {"name": email.split("@")[0], "role": "officer"})
        return self.client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
    
    async def sign_out(self, access_token: str):
        if self.mock_mode:
            return True
        self.client.auth.sign_out()
        return True
    
    async def get_user(self, access_token: str):
        if self.mock_mode:
            return None
        return self.client.auth.get_user(access_token)


class SupabaseDB:
    """Supabase Database operations with mock fallback"""
    
    def __init__(self):
        self.client = get_supabase_client()
        self.mock_mode = self.client is None
    
    async def get_user_profile(self, user_id: str):
        if self.mock_mode:
            return {"id": user_id, "name": "Demo User", "role": "officer", "email": "demo@example.com"}
        response = self.client.table("users").select("*").eq("id", user_id).single().execute()
        return response.data
    
    async def create_user_profile(self, user_id: str, email: str, name: str, role: str = "user"):
        if self.mock_mode:
            return {"id": user_id, "email": email, "name": name, "role": role}
        data = {"id": user_id, "email": email, "name": name, "role": role}
        response = self.client.table("users").insert(data).execute()
        return response.data[0] if response.data else None
    
    async def get_verified_posts(self, status: str = None, limit: int = 20, offset: int = 0):
        if self.mock_mode:
            return get_mock_verified_posts(status)
        query = self.client.table("verified_posts").select("*").eq("is_public", True)
        if status:
            query = query.eq("verification_status", status)
        response = query.order("analyzed_at", desc=True).range(offset, offset + limit - 1).execute()
        return response.data or []
    
    async def get_alerts(self, status: str = None, severity: str = None):
        if self.mock_mode:
            return get_mock_alerts()
        query = self.client.table("alerts").select("*")
        if status:
            query = query.eq("status", status)
        if severity:
            query = query.eq("severity", severity)
        response = query.order("created_at", desc=True).execute()
        return response.data or []
    
    async def get_campaigns(self, status: str = None):
        if self.mock_mode:
            return get_mock_campaigns()
        query = self.client.table("campaigns").select("*")
        if status:
            query = query.eq("status", status)
        response = query.order("first_detected", desc=True).execute()
        return response.data or []


# Mock classes for demo mode
class MockUser:
    def __init__(self, email, metadata):
        self.id = "demo_user_123"
        self.email = email
        self.user_metadata = metadata or {}

class MockSession:
    def __init__(self):
        self.access_token = "demo_access_token_123"
        self.refresh_token = "demo_refresh_token_123"
        self.expires_in = 3600

class MockAuthResponse:
    def __init__(self, email, metadata):
        self.user = MockUser(email, metadata)
        self.session = MockSession()


# Mock data functions
def get_mock_verified_posts(status=None):
    posts = [
        {"id": "1", "title": "Climate Report Manipulation", "verification_status": "fake", "confidence_score": 0.94, "content_preview": "Altered satellite imagery...", "analyzed_at": "2026-02-02T10:00:00Z"},
        {"id": "2", "title": "Election Update Verified", "verification_status": "real", "confidence_score": 0.98, "content_preview": "Official statement confirmed...", "analyzed_at": "2026-02-02T09:30:00Z"},
        {"id": "3", "title": "Viral Health Claim", "verification_status": "fake", "confidence_score": 0.87, "content_preview": "Unverified medical claims...", "analyzed_at": "2026-02-02T09:00:00Z"},
    ]
    if status:
        return [p for p in posts if p["verification_status"] == status]
    return posts

def get_mock_alerts():
    return [
        {"id": "1", "title": "Critical: Viral Disinformation Campaign", "description": "High-confidence fake content spreading", "severity": "critical", "status": "new", "confidence_score": 0.97, "created_at": "2026-02-02T11:00:00Z"},
        {"id": "2", "title": "Manipulated Image Detected", "description": "Deepfake image with political implications", "severity": "high", "status": "acknowledged", "confidence_score": 0.89, "created_at": "2026-02-02T10:30:00Z"},
    ]

def get_mock_campaigns():
    return [
        {"id": "1", "name": "Operation Infodemic", "status": "active", "severity": "critical", "total_posts": 1247, "estimated_reach": 2500000, "first_detected": "2026-01-28T00:00:00Z"},
        {"id": "2", "name": "Health Misinformation Wave", "status": "investigating", "severity": "high", "total_posts": 523, "estimated_reach": 890000, "first_detected": "2026-01-30T00:00:00Z"},
    ]


# Singleton instances
supabase_auth = SupabaseAuth()
supabase_db = SupabaseDB()
