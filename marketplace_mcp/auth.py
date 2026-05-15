"""
Authentication module for MCP server.

Supports:
- JWT token validation
- Guest mode (no auth required for public endpoints)
- User context extraction
"""

import os
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from fastapi import HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError

# Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "")
JWT_ALGORITHM = "HS256"

security = HTTPBearer(auto_error=False)


class AuthUser:
    """Authenticated user context."""
    def __init__(self, user_id: str, payload: Dict[str, Any]):
        self.user_id = user_id
        self.payload = payload
        self.organization_id = payload.get("org_id")
        self.roles = payload.get("roles", [])
    
    def has_role(self, role: str) -> bool:
        return role in self.roles
    
    def is_seller(self) -> bool:
        return "seller" in self.roles or "manager" in self.roles


async def verify_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
) -> Optional[AuthUser]:
    """
    Verify JWT token and return user context.
    
    Returns None for guest (no token provided).
    Raises HTTPException for invalid tokens.
    """
    if credentials is None:
        return None  # Guest mode
    
    token = credentials.credentials
    
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
        
        if not user_id:
            raise HTTPException(
                status_code=401, 
                detail="Invalid token: no user ID"
            )
        
        return AuthUser(user_id, payload)
    
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")


def require_auth(
    user: Optional[AuthUser] = Depends(verify_token),
) -> AuthUser:
    """Require authentication (no guest access)."""
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    return user


def optional_auth(
    user: Optional[AuthUser] = Depends(verify_token),
) -> Optional[AuthUser]:
    """Optional authentication (guest allowed)."""
    return user


def create_test_token(
    user_id: str, 
    roles: list = None, 
    org_id: str = None,
    expires_in_hours: int = 24,
) -> str:
    """Create a test JWT token for development."""
    payload = {
        "sub": user_id,
        "roles": roles or ["customer"],
        "org_id": org_id,
        "exp": datetime.utcnow() + timedelta(hours=expires_in_hours),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)