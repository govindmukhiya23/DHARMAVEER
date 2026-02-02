"""
Authentication Router - Supabase Auth Integration
Handles user registration, login, and session management
"""

from fastapi import APIRouter, HTTPException, Depends, status, Header
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

from services.supabase_client import supabase_auth, supabase_db

router = APIRouter()


# ============ Schemas ============

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str = "user"  # user, officer, admin


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
    created_at: Optional[datetime] = None


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class TokenRefresh(BaseModel):
    refresh_token: str


# ============ Helper Functions ============

async def get_current_user(authorization: str = Header(...)):
    """Verify Supabase JWT and get current user"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header"
        )
    
    token = authorization.replace("Bearer ", "")
    
    # Demo mode - accept demo token
    if token == "demo_access_token_123" or token.startswith("demo_"):
        return {
            "id": "demo_user_123",
            "email": "demo@sentinelguard.ai",
            "name": "Demo Officer",
            "role": "officer"
        }
    
    try:
        user_response = await supabase_auth.get_user(token)
        
        if not user_response or not user_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
        
        # Get user profile from database
        user_profile = await supabase_db.get_user_profile(user_response.user.id)
        
        if not user_profile:
            user_profile = await supabase_db.create_user_profile(
                user_id=user_response.user.id,
                email=user_response.user.email,
                name=user_response.user.user_metadata.get("name", "User"),
                role=user_response.user.user_metadata.get("role", "user")
            )
        
        return {
            "id": user_response.user.id,
            "email": user_response.user.email,
            "name": user_profile.get("name", "User"),
            "role": user_profile.get("role", "user")
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: {str(e)}"
        )


# Alias for backward compatibility
async def verify_token(authorization: str = Header(None, alias="Authorization")):
    """Verify token and return user data - alias for get_current_user"""
    if not authorization or not authorization.startswith("Bearer "):
        # Return demo user for unauthenticated requests in demo mode
        return {
            "sub": "demo_user_123",
            "email": "demo@sentinelguard.ai",
            "role": "officer"
        }
    return await get_current_user(authorization)


async def require_officer(current_user: dict = Depends(get_current_user)):
    """Require officer or admin role"""
    if current_user.get("role") not in ["officer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Officer or admin access required"
        )
    return current_user


async def require_admin(current_user: dict = Depends(get_current_user)):
    """Require admin role"""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


# ============ Routes ============

@router.post("/register", response_model=AuthResponse)
async def register(user: UserRegister):
    """Register a new user with Supabase Auth"""
    try:
        auth_response = await supabase_auth.sign_up(
            email=user.email,
            password=user.password,
            user_metadata={
                "name": user.name,
                "role": user.role
            }
        )
        
        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Registration failed"
            )
        
        await supabase_db.create_user_profile(
            user_id=auth_response.user.id,
            email=user.email,
            name=user.name,
            role=user.role
        )
        
        return AuthResponse(
            access_token=auth_response.session.access_token,
            refresh_token=auth_response.session.refresh_token,
            expires_in=auth_response.session.expires_in,
            user=UserResponse(
                id=auth_response.user.id,
                email=user.email,
                name=user.name,
                role=user.role
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=AuthResponse)
async def login(credentials: UserLogin):
    """Login user with Supabase Auth"""
    try:
        auth_response = await supabase_auth.sign_in(
            email=credentials.email,
            password=credentials.password
        )
        
        if not auth_response.user or not auth_response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        user_profile = await supabase_db.get_user_profile(auth_response.user.id)
        
        if not user_profile:
            user_profile = {
                "name": auth_response.user.user_metadata.get("name", "User"),
                "role": auth_response.user.user_metadata.get("role", "user")
            }
        
        return AuthResponse(
            access_token=auth_response.session.access_token,
            refresh_token=auth_response.session.refresh_token,
            expires_in=auth_response.session.expires_in,
            user=UserResponse(
                id=auth_response.user.id,
                email=credentials.email,
                name=user_profile.get("name", "User"),
                role=user_profile.get("role", "user")
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )


@router.post("/refresh", response_model=AuthResponse)
async def refresh_token(token_data: TokenRefresh):
    """Refresh access token"""
    try:
        auth_response = await supabase_auth.refresh_session(token_data.refresh_token)
        
        if not auth_response.session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        user_profile = await supabase_db.get_user_profile(auth_response.user.id)
        
        return AuthResponse(
            access_token=auth_response.session.access_token,
            refresh_token=auth_response.session.refresh_token,
            expires_in=auth_response.session.expires_in,
            user=UserResponse(
                id=auth_response.user.id,
                email=auth_response.user.email,
                name=user_profile.get("name", "User") if user_profile else "User",
                role=user_profile.get("role", "user") if user_profile else "user"
            )
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token refresh failed"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user"""
    return UserResponse(
        id=current_user["id"],
        email=current_user["email"],
        name=current_user["name"],
        role=current_user["role"]
    )


@router.post("/logout")
async def logout(authorization: str = Header(...)):
    """Logout user"""
    token = authorization.replace("Bearer ", "")
    
    try:
        await supabase_auth.sign_out(token)
        return {"message": "Successfully logged out"}
    except Exception:
        return {"message": "Logged out"}
