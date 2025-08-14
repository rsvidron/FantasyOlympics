import httpx
import secrets
from urllib.parse import urlencode
from typing import Optional, Dict, Any
from fastapi import HTTPException
from config import settings

class YahooOAuthService:
    def __init__(self):
        self.client_id = settings.YAHOO_CLIENT_ID
        self.client_secret = settings.YAHOO_CLIENT_SECRET
        self.redirect_uri = settings.YAHOO_REDIRECT_URI
        self.authorization_url = settings.YAHOO_AUTHORIZATION_URL
        self.token_url = settings.YAHOO_TOKEN_URL
        self.userinfo_url = settings.YAHOO_USERINFO_URL

    def get_authorization_url(self, state: str) -> str:
        """Generate Yahoo OAuth authorization URL"""
        params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'response_type': 'code',
            'scope': 'openid profile email',
            'state': state,
            'nonce': secrets.token_urlsafe(32)
        }
        return f"{self.authorization_url}?{urlencode(params)}"

    async def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        """Exchange authorization code for access token"""
        data = {
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': self.redirect_uri,
            'client_id': self.client_id,
            'client_secret': self.client_secret
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.token_url,
                data=data,
                headers={'Content-Type': 'application/x-www-form-urlencoded'}
            )

            if response.status_code != 200:
                raise HTTPException(
                    status_code=400,
                    detail=f"Failed to exchange code for token: {response.text}"
                )

            return response.json()

    async def get_user_info(self, access_token: str) -> Dict[str, Any]:
        """Get user information from Yahoo using access token"""
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.userinfo_url, headers=headers)

            if response.status_code != 200:
                raise HTTPException(
                    status_code=400,
                    detail=f"Failed to get user info: {response.text}"
                )

            return response.json()

    def generate_state(self) -> str:
        """Generate a secure random state parameter"""
        return secrets.token_urlsafe(32)

yahoo_oauth = YahooOAuthService() 