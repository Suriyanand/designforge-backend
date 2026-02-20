"""
Application Configuration
"""
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # AI/ML APIs
    gemini_api_key: str
    
    # Database
    supabase_url: str
    supabase_key: str
    qdrant_url: str
    qdrant_api_key: str
    
    # GitHub Integration (optional)
    github_token: str = ""
    
    # Application Settings (optional)
    environment: str = "development"
    debug: bool = True
    
    # CORS
    allowed_origins: list = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://*.vercel.app",  # Vercel preview deployments
        "https://your-app.vercel.app"  # Your production URL (update later)
    ]

    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # NEW: Ignore extra fields in .env

@lru_cache()
def get_settings() -> Settings:
    return Settings()