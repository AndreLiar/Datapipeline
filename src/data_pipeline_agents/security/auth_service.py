"""
Authentication service for Data Pipeline Agents
Provides JWT-based authentication and authorization
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext

logger = logging.getLogger(__name__)

class AuthService:
    def __init__(self):
        # In production, use environment variables
        self.secret_key = "your-secret-key-change-in-production"
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
        
        # Password hashing
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        # Security scheme
        self.security = HTTPBearer()
        
        # Mock user database (replace with real database)
        self.users_db = {
            "admin": {
                "username": "admin",
                "hashed_password": self.get_password_hash("admin123"),
                "role": "admin",
                "permissions": ["read", "write", "admin"]
            }
        }
    
    async def initialize(self):
        """Initialize authentication service"""
        logger.info("🔐 Authentication service initialized")
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Hash password"""
        return self.pwd_context.hash(password)
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate user credentials"""
        user = self.users_db.get(username)
        if not user:
            return None
        if not self.verify_password(password, user["hashed_password"]):
            return None
        return user
    
    async def create_access_token(self, data: Dict[str, Any]) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    async def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            username: str = payload.get("sub")
            if username is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid authentication credentials",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            return payload
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials", 
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    async def get_current_user(
        self, 
        credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())
    ) -> str:
        """Get current authenticated user"""
        token = credentials.credentials
        payload = await self.verify_token(token)
        username = payload.get("sub")
        
        user = self.users_db.get(username)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return username

# Global auth service instance
auth_service = AuthService()

# Dependency function for FastAPI
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())
) -> str:
    """FastAPI dependency for getting current user"""
    return await auth_service.get_current_user(credentials)
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from enum import Enum
from dataclasses import dataclass, field
import logging
import json
from pathlib import Path

class UserRole(Enum):
    """User roles with hierarchical permissions."""
    ADMIN = "admin"
    MANAGER = "manager"
    ANALYST = "analyst"
    VIEWER = "viewer"

class Permission(Enum):
    """Granular permissions for system resources."""
    # Workflow permissions
    WORKFLOW_CREATE = "workflow:create"
    WORKFLOW_READ = "workflow:read"
    WORKFLOW_UPDATE = "workflow:update"
    WORKFLOW_DELETE = "workflow:delete"
    WORKFLOW_EXECUTE = "workflow:execute"
    
    # Agent permissions
    AGENT_REGISTER = "agent:register"
    AGENT_READ = "agent:read"
    AGENT_UPDATE = "agent:update"
    AGENT_DELETE = "agent:delete"
    AGENT_CONTROL = "agent:control"
    
    # Data permissions
    DATA_READ = "data:read"
    DATA_WRITE = "data:write"
    DATA_DELETE = "data:delete"
    
    # System permissions
    SYSTEM_CONFIG = "system:config"
    USER_MANAGE = "user:manage"
    MONITOR_VIEW = "monitor:view"
    MONITOR_ADMIN = "monitor:admin"

@dataclass
class User:
    """User entity with authentication and authorization data."""
    user_id: str
    username: str
    email: str
    password_hash: str
    role: UserRole
    permissions: List[Permission] = field(default_factory=list)
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    last_login: Optional[datetime] = None
    failed_login_attempts: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AuthToken:
    """Authentication token with metadata."""
    token: str
    user_id: str
    username: str
    role: UserRole
    permissions: List[Permission]
    expires_at: datetime
    refresh_token: Optional[str] = None

class AuthenticationService:
    """
    Authentication and authorization service.
    
    Provides JWT-based authentication with role-based access control,
    password management, and session handling.
    """
    
    def __init__(
        self,
        secret_key: str = None,
        token_expiry_minutes: int = 60,
        refresh_token_expiry_days: int = 30,
        max_failed_attempts: int = 5,
        storage_path: str = "auth_data"
    ):
        """
        Initialize authentication service.
        
        Args:
            secret_key: JWT signing secret (generated if not provided)
            token_expiry_minutes: Access token expiry time
            refresh_token_expiry_days: Refresh token expiry time
            max_failed_attempts: Maximum failed login attempts before lockout
            storage_path: Path for storing user data
        """
        self.logger = logging.getLogger(__name__)
        self.secret_key = secret_key or secrets.token_urlsafe(32)
        self.token_expiry_minutes = token_expiry_minutes
        self.refresh_token_expiry_days = refresh_token_expiry_days
        self.max_failed_attempts = max_failed_attempts
        
        # Storage
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        # In-memory storage (replace with database in production)
        self.users: Dict[str, User] = {}
        self.refresh_tokens: Dict[str, str] = {}  # refresh_token -> user_id
        self.revoked_tokens: set = set()
        
        # Role-based permissions
        self.role_permissions = self._initialize_role_permissions()
        
        # Load existing users
        self._load_users()
        
        # Create default admin user if none exists
        if not any(user.role == UserRole.ADMIN for user in self.users.values()):
            self._create_default_admin()
        
        self.logger.info("Authentication service initialized")
    
    def _initialize_role_permissions(self) -> Dict[UserRole, List[Permission]]:
        """Initialize default permissions for each role."""
        
        return {
            UserRole.ADMIN: [
                # Full access to everything
                Permission.WORKFLOW_CREATE, Permission.WORKFLOW_READ, 
                Permission.WORKFLOW_UPDATE, Permission.WORKFLOW_DELETE, Permission.WORKFLOW_EXECUTE,
                Permission.AGENT_REGISTER, Permission.AGENT_READ, 
                Permission.AGENT_UPDATE, Permission.AGENT_DELETE, Permission.AGENT_CONTROL,
                Permission.DATA_READ, Permission.DATA_WRITE, Permission.DATA_DELETE,
                Permission.SYSTEM_CONFIG, Permission.USER_MANAGE,
                Permission.MONITOR_VIEW, Permission.MONITOR_ADMIN
            ],
            UserRole.MANAGER: [
                # Workflow and agent management
                Permission.WORKFLOW_CREATE, Permission.WORKFLOW_READ, 
                Permission.WORKFLOW_UPDATE, Permission.WORKFLOW_DELETE, Permission.WORKFLOW_EXECUTE,
                Permission.AGENT_REGISTER, Permission.AGENT_READ, 
                Permission.AGENT_UPDATE, Permission.AGENT_CONTROL,
                Permission.DATA_READ, Permission.DATA_WRITE,
                Permission.MONITOR_VIEW, Permission.MONITOR_ADMIN
            ],
            UserRole.ANALYST: [
                # Workflow execution and data analysis
                Permission.WORKFLOW_READ, Permission.WORKFLOW_EXECUTE,
                Permission.AGENT_READ,
                Permission.DATA_READ, Permission.DATA_WRITE,
                Permission.MONITOR_VIEW
            ],
            UserRole.VIEWER: [
                # Read-only access
                Permission.WORKFLOW_READ,
                Permission.AGENT_READ,
                Permission.DATA_READ,
                Permission.MONITOR_VIEW
            ]
        }
    
    def _create_default_admin(self):
        """Create default admin user."""
        
        admin_user = self.create_user(
            username="admin",
            email="admin@datapipeline.com",
            password="admin123",  # Should be changed immediately
            role=UserRole.ADMIN
        )
        
        self.logger.warning("Default admin user created with username 'admin' and password 'admin123'")
        self.logger.warning("PLEASE CHANGE THE DEFAULT PASSWORD IMMEDIATELY!")
    
    # ==============================================
    # USER MANAGEMENT
    # ==============================================
    
    def create_user(
        self,
        username: str,
        email: str,
        password: str,
        role: UserRole,
        permissions: List[Permission] = None
    ) -> str:
        """
        Create a new user.
        
        Args:
            username: Unique username
            email: User email address
            password: Plain text password (will be hashed)
            role: User role
            permissions: Additional permissions (optional)
            
        Returns:
            User ID of created user
        """
        
        # Check if user already exists
        if any(user.username == username for user in self.users.values()):
            raise ValueError(f"User {username} already exists")
        
        if any(user.email == email for user in self.users.values()):
            raise ValueError(f"Email {email} already registered")
        
        # Generate user ID
        user_id = secrets.token_urlsafe(16)
        
        # Hash password
        password_hash = self._hash_password(password)
        
        # Get role permissions
        role_perms = self.role_permissions.get(role, [])
        user_permissions = list(set(role_perms + (permissions or [])))
        
        # Create user
        user = User(
            user_id=user_id,
            username=username,
            email=email,
            password_hash=password_hash,
            role=role,
            permissions=user_permissions
        )
        
        self.users[user_id] = user
        self._save_users()
        
        self.logger.info(f"Created user {username} with role {role.value}")
        return user_id
    
    def authenticate_user(self, username: str, password: str) -> Optional[AuthToken]:
        """
        Authenticate user with username and password.
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            Authentication token if successful, None otherwise
        """
        
        # Find user
        user = self._find_user_by_username(username)
        if not user:
            self.logger.warning(f"Authentication failed: user {username} not found")
            return None
        
        # Check if user is active
        if not user.is_active:
            self.logger.warning(f"Authentication failed: user {username} is inactive")
            return None
        
        # Check if user is locked out
        if user.failed_login_attempts >= self.max_failed_attempts:
            self.logger.warning(f"Authentication failed: user {username} is locked out")
            return None
        
        # Verify password
        if not self._verify_password(password, user.password_hash):
            user.failed_login_attempts += 1
            self._save_users()
            self.logger.warning(f"Authentication failed: invalid password for user {username}")
            return None
        
        # Successful authentication
        user.failed_login_attempts = 0
        user.last_login = datetime.now()
        self._save_users()
        
        # Generate tokens
        access_token = self._generate_access_token(user)
        refresh_token = self._generate_refresh_token(user)
        
        self.logger.info(f"User {username} authenticated successfully")
        
        return AuthToken(
            token=access_token,
            user_id=user.user_id,
            username=user.username,
            role=user.role,
            permissions=user.permissions,
            expires_at=datetime.now() + timedelta(minutes=self.token_expiry_minutes),
            refresh_token=refresh_token
        )
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify and decode JWT token.
        
        Args:
            token: JWT token
            
        Returns:
            Token payload if valid, None otherwise
        """
        
        try:
            # Check if token is revoked
            if token in self.revoked_tokens:
                return None
            
            # Decode token
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            
            # Check if user still exists and is active
            user = self.users.get(payload['user_id'])
            if not user or not user.is_active:
                return None
            
            return payload
            
        except jwt.ExpiredSignatureError:
            self.logger.debug("Token expired")
            return None
        except jwt.InvalidTokenError:
            self.logger.debug("Invalid token")
            return None
    
    def refresh_access_token(self, refresh_token: str) -> Optional[str]:
        """
        Generate new access token using refresh token.
        
        Args:
            refresh_token: Valid refresh token
            
        Returns:
            New access token if successful, None otherwise
        """
        
        try:
            # Verify refresh token
            payload = jwt.decode(refresh_token, self.secret_key, algorithms=['HS256'])
            
            if payload['type'] != 'refresh':
                return None
            
            user_id = payload['user_id']
            user = self.users.get(user_id)
            
            if not user or not user.is_active:
                return None
            
            # Check if refresh token is still valid
            if refresh_token not in self.refresh_tokens:
                return None
            
            # Generate new access token
            new_token = self._generate_access_token(user)
            
            self.logger.info(f"Access token refreshed for user {user.username}")
            return new_token
            
        except jwt.InvalidTokenError:
            return None
    
    def revoke_token(self, token: str):
        """Add token to revoked list."""
        self.revoked_tokens.add(token)
    
    def logout_user(self, refresh_token: str):
        """Logout user by revoking refresh token."""
        if refresh_token in self.refresh_tokens:
            del self.refresh_tokens[refresh_token]
    
    # ==============================================
    # AUTHORIZATION
    # ==============================================
    
    def check_permission(self, user_id: str, permission: Permission) -> bool:
        """
        Check if user has specific permission.
        
        Args:
            user_id: User ID
            permission: Required permission
            
        Returns:
            True if user has permission, False otherwise
        """
        
        user = self.users.get(user_id)
        if not user or not user.is_active:
            return False
        
        return permission in user.permissions
    
    def check_permissions(self, user_id: str, permissions: List[Permission], require_all: bool = True) -> bool:
        """
        Check if user has multiple permissions.
        
        Args:
            user_id: User ID
            permissions: Required permissions
            require_all: If True, user must have all permissions. If False, any permission is sufficient.
            
        Returns:
            True if permission check passes, False otherwise
        """
        
        user = self.users.get(user_id)
        if not user or not user.is_active:
            return False
        
        user_perms = set(user.permissions)
        required_perms = set(permissions)
        
        if require_all:
            return required_perms.issubset(user_perms)
        else:
            return bool(required_perms.intersection(user_perms))
    
    def get_user_permissions(self, user_id: str) -> List[Permission]:
        """Get all permissions for a user."""
        
        user = self.users.get(user_id)
        if not user:
            return []
        
        return user.permissions
    
    # ==============================================
    # USER MANAGEMENT OPERATIONS
    # ==============================================
    
    def update_user_role(self, user_id: str, new_role: UserRole, admin_user_id: str) -> bool:
        """
        Update user role (admin only).
        
        Args:
            user_id: User to update
            new_role: New role
            admin_user_id: Admin user performing the action
            
        Returns:
            True if successful, False otherwise
        """
        
        # Check admin permissions
        if not self.check_permission(admin_user_id, Permission.USER_MANAGE):
            return False
        
        user = self.users.get(user_id)
        if not user:
            return False
        
        # Update role and permissions
        user.role = new_role
        user.permissions = self.role_permissions.get(new_role, [])
        
        self._save_users()
        self.logger.info(f"Updated user {user.username} role to {new_role.value}")
        return True
    
    def deactivate_user(self, user_id: str, admin_user_id: str) -> bool:
        """Deactivate user account (admin only)."""
        
        if not self.check_permission(admin_user_id, Permission.USER_MANAGE):
            return False
        
        user = self.users.get(user_id)
        if not user:
            return False
        
        user.is_active = False
        self._save_users()
        
        self.logger.info(f"Deactivated user {user.username}")
        return True
    
    def reset_password(self, user_id: str, new_password: str, admin_user_id: str) -> bool:
        """Reset user password (admin only)."""
        
        if not self.check_permission(admin_user_id, Permission.USER_MANAGE):
            return False
        
        user = self.users.get(user_id)
        if not user:
            return False
        
        user.password_hash = self._hash_password(new_password)
        user.failed_login_attempts = 0
        self._save_users()
        
        self.logger.info(f"Reset password for user {user.username}")
        return True
    
    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """Change user's own password."""
        
        user = self.users.get(user_id)
        if not user:
            return False
        
        # Verify old password
        if not self._verify_password(old_password, user.password_hash):
            return False
        
        user.password_hash = self._hash_password(new_password)
        self._save_users()
        
        self.logger.info(f"Password changed for user {user.username}")
        return True
    
    def list_users(self, admin_user_id: str) -> List[Dict[str, Any]]:
        """List all users (admin only)."""
        
        if not self.check_permission(admin_user_id, Permission.USER_MANAGE):
            return []
        
        return [
            {
                'user_id': user.user_id,
                'username': user.username,
                'email': user.email,
                'role': user.role.value,
                'is_active': user.is_active,
                'created_at': user.created_at.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None,
                'failed_attempts': user.failed_login_attempts
            }
            for user in self.users.values()
        ]
    
    # ==============================================
    # PRIVATE METHODS
    # ==============================================
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt."""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash."""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def _find_user_by_username(self, username: str) -> Optional[User]:
        """Find user by username."""
        for user in self.users.values():
            if user.username == username:
                return user
        return None
    
    def _generate_access_token(self, user: User) -> str:
        """Generate JWT access token."""
        
        payload = {
            'user_id': user.user_id,
            'username': user.username,
            'role': user.role.value,
            'permissions': [p.value for p in user.permissions],
            'type': 'access',
            'iat': datetime.utcnow(),
            'exp': datetime.utcnow() + timedelta(minutes=self.token_expiry_minutes)
        }
        
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def _generate_refresh_token(self, user: User) -> str:
        """Generate JWT refresh token."""
        
        payload = {
            'user_id': user.user_id,
            'type': 'refresh',
            'iat': datetime.utcnow(),
            'exp': datetime.utcnow() + timedelta(days=self.refresh_token_expiry_days)
        }
        
        refresh_token = jwt.encode(payload, self.secret_key, algorithm='HS256')
        self.refresh_tokens[refresh_token] = user.user_id
        
        return refresh_token
    
    def _save_users(self):
        """Save users to persistent storage."""
        
        users_data = {}
        for user_id, user in self.users.items():
            users_data[user_id] = {
                'user_id': user.user_id,
                'username': user.username,
                'email': user.email,
                'password_hash': user.password_hash,
                'role': user.role.value,
                'permissions': [p.value for p in user.permissions],
                'is_active': user.is_active,
                'created_at': user.created_at.isoformat(),
                'last_login': user.last_login.isoformat() if user.last_login else None,
                'failed_login_attempts': user.failed_login_attempts,
                'metadata': user.metadata
            }
        
        users_file = self.storage_path / "users.json"
        with open(users_file, 'w') as f:
            json.dump(users_data, f, indent=2)
    
    def _load_users(self):
        """Load users from persistent storage."""
        
        users_file = self.storage_path / "users.json"
        if not users_file.exists():
            return
        
        try:
            with open(users_file, 'r') as f:
                users_data = json.load(f)
            
            for user_id, data in users_data.items():
                user = User(
                    user_id=data['user_id'],
                    username=data['username'],
                    email=data['email'],
                    password_hash=data['password_hash'],
                    role=UserRole(data['role']),
                    permissions=[Permission(p) for p in data['permissions']],
                    is_active=data['is_active'],
                    created_at=datetime.fromisoformat(data['created_at']),
                    last_login=datetime.fromisoformat(data['last_login']) if data['last_login'] else None,
                    failed_login_attempts=data['failed_login_attempts'],
                    metadata=data.get('metadata', {})
                )
                self.users[user_id] = user
            
            self.logger.info(f"Loaded {len(self.users)} users from storage")
            
        except Exception as e:
            self.logger.error(f"Failed to load users: {e}")

# ==============================================
# UTILITY FUNCTIONS
# ==============================================

def create_auth_service(
    secret_key: str = None,
    token_expiry_minutes: int = 60,
    storage_path: str = "auth_data"
) -> AuthenticationService:
    """Create authentication service instance."""
    
    return AuthenticationService(
        secret_key=secret_key,
        token_expiry_minutes=token_expiry_minutes,
        storage_path=storage_path
    )