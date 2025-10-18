"""
Authentication API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel

from ...security.auth_service import AuthService

router = APIRouter()
security = HTTPBearer()
auth_service = AuthService()

class LoginRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    username: str

@router.post("/login", response_model=Token)
async def login(login_request: LoginRequest):
    """Authenticate user and return access token"""
    
    # For demo purposes, using simple authentication
    # In production, this would validate against a proper user database
    if login_request.username == "admin" and login_request.password == "admin123":
        token = await auth_service.create_access_token({"sub": login_request.username})
        return Token(
            access_token=token,
            token_type="bearer",
            username=login_request.username
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.get("/me")
async def get_current_user_info(current_user: str = Depends(auth_service.get_current_user)):
    """Get current user information"""
    return {
        "username": current_user,
        "role": "admin",  # In production, get from database
        "permissions": ["read", "write", "admin"]
    }

@router.post("/logout")
async def logout(current_user: str = Depends(auth_service.get_current_user)):
    """Logout user (client should discard token)"""
    return {"message": "Successfully logged out"}

@router.post("/refresh")
async def refresh_token(current_user: str = Depends(auth_service.get_current_user)):
    """Refresh access token"""
    new_token = await auth_service.create_access_token({"sub": current_user})
    return Token(
        access_token=new_token,
        token_type="bearer",
        username=current_user
    )