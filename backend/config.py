"""
Configuration settings for SentinelGuard
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # App Settings
    APP_NAME: str = "SentinelGuard"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database - Supabase
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""  # Anon/Public key
    SUPABASE_SERVICE_KEY: str = ""  # Service role key (for admin operations)
    
    # AI API Keys
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    
    # Analysis Settings
    TEXT_WEIGHT: float = 0.4
    IMAGE_WEIGHT: float = 0.3
    AUDIO_WEIGHT: float = 0.2
    VIDEO_WEIGHT: float = 0.1
    
    # Alert Thresholds
    FAKE_THRESHOLD: float = 0.7
    HIGH_SEVERITY_THRESHOLD: float = 0.9
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
