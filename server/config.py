import os
from typing import Optional

class Settings:
    # Yahoo OAuth Configuration
    YAHOO_CLIENT_ID: Optional[str] = os.getenv("YAHOO_CLIENT_ID")
    YAHOO_CLIENT_SECRET: Optional[str] = os.getenv("YAHOO_CLIENT_SECRET")
    YAHOO_REDIRECT_URI: str = os.getenv("YAHOO_REDIRECT_URI", "http://localhost:3001/api/auth/yahoo/callback")
    
    # Yahoo OAuth URLs
    YAHOO_AUTHORIZATION_URL: str = "https://api.login.yahoo.com/oauth2/request_auth"
    YAHOO_TOKEN_URL: str = "https://api.login.yahoo.com/oauth2/get_token"
    YAHOO_USERINFO_URL: str = "https://api.login.yahoo.com/openid_connect/v1/userinfo"
    
    # Application URLs
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
    BACKEND_URL: str = os.getenv("BACKEND_URL", "http://localhost:3001")
    
    # JWT Configuration
    JWT_SECRET: str = os.getenv("JWT_SECRET", "fantasy-olympics-secret-key-2025")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 24

settings = Settings()

# Validation
def validate_oauth_config() -> bool:
    """Validate that required OAuth configuration is present"""
    if not settings.YAHOO_CLIENT_ID or not settings.YAHOO_CLIENT_SECRET:
        print("Warning: Yahoo OAuth credentials not configured. Set YAHOO_CLIENT_ID and YAHOO_CLIENT_SECRET environment variables.")
        return False
    return True 