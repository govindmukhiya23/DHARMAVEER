"""
SentinelGuard - FastAPI Backend
AI-Powered Multi-Modal Disinformation Monitoring & Verification Platform
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uvicorn

from routers import auth, posts, analysis, alerts, campaigns, monitoring
from config import settings

# Initialize FastAPI app
app = FastAPI(
    title="SentinelGuard API",
    description="AI-Powered Multi-Modal Disinformation Monitoring & Verification Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(posts.router, prefix="/posts", tags=["Posts"])
app.include_router(analysis.router, prefix="/analyze", tags=["Analysis"])
app.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])
app.include_router(campaigns.router, prefix="/campaigns", tags=["Campaigns"])
app.include_router(monitoring.router)  # Already has /monitoring prefix


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "SentinelGuard API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "ai_services": "available",
        "timestamp": datetime.utcnow().isoformat()
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
