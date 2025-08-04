"""
Security management using OOP principles
"""

import jwt
import bcrypt
import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from flask import Flask, request, jsonify
from functools import wraps


class PasswordManager:
    """
    Password hashing and verification manager
    """
    
    def __init__(self, rounds: int = 12):
        """
        Initialize password manager
        
        Args:
            rounds: Number of bcrypt rounds
        """
        self.rounds = rounds
    
    def hash_password(self, password: str) -> str:
        """
        Hash password using bcrypt
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password
        """
        # Přidat pepper pro extra bezpečnost
        pepper = "your-pepper-key-change-in-production"
        salted_password = password + pepper
        
        salt = bcrypt.gensalt(rounds=self.rounds)
        hashed = bcrypt.hashpw(salted_password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """
        Verify password against hash
        
        Args:
            password: Plain text password
            hashed_password: Hashed password
            
        Returns:
            True if password matches
        """
        pepper = "your-pepper-key-change-in-production"
        salted_password = password + pepper
        
        return bcrypt.checkpw(
            salted_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )


class JWTManager:
    """
    JWT token management with enhanced security
    """
    
    def __init__(self, secret_key: str, access_token_expires: str, refresh_token_expires: str):
        """
        Initialize JWT manager
        
        Args:
            secret_key: JWT secret key (should be at least 32 bytes)
            access_token_expires: Access token expiration time
            refresh_token_expires: Refresh token expiration time
        """
        # Validate secret key strength
        if len(secret_key) < 32:
            raise ValueError("JWT secret key must be at least 32 characters long")
        
        self.secret_key = secret_key
        self.access_token_expires = self._parse_expires(access_token_expires)
        self.refresh_token_expires = self._parse_expires(refresh_token_expires)
    
    def _parse_expires(self, expires_str: str) -> timedelta:
        """Parse expiration string to timedelta"""
        if expires_str.endswith('h'):
            hours = int(expires_str[:-1])
            return timedelta(hours=hours)
        elif expires_str.endswith('d'):
            days = int(expires_str[:-1])
            return timedelta(days=days)
        else:
            return timedelta(hours=24)
    
    def create_access_token(self, user_id: str, username: str, role: str) -> str:
        """
        Create access token with enhanced security
        
        Args:
            user_id: User ID
            username: Username
            role: User role
            
        Returns:
            JWT access token
        """
        payload = {
            'user_id': user_id,
            'username': username,
            'role': role,
            'exp': datetime.utcnow() + self.access_token_expires,
            'iat': datetime.utcnow(),
            'type': 'access',
            'jti': secrets.token_urlsafe(32),  # JWT ID for token revocation
            'iss': 'pythonus-api',  # Issuer
            'aud': 'pythonus-frontend'  # Audience
        }
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def create_refresh_token(self, user_id: str) -> str:
        """
        Create refresh token with enhanced security
        
        Args:
            user_id: User ID
            
        Returns:
            JWT refresh token
        """
        payload = {
            'user_id': user_id,
            'exp': datetime.utcnow() + self.refresh_token_expires,
            'iat': datetime.utcnow(),
            'type': 'refresh',
            'jti': secrets.token_urlsafe(32),
            'iss': 'pythonus-api',
            'aud': 'pythonus-frontend'
        }
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify JWT token with enhanced validation
        
        Args:
            token: JWT token
            
        Returns:
            Token payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(
                token, 
                self.secret_key, 
                algorithms=['HS256'],
                issuer='pythonus-api',
                audience='pythonus-frontend'
            )
            
            # Additional validation
            if payload.get('type') not in ['access', 'refresh']:
                return None
                
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def decode_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Decode JWT token without verification (for debugging only)
        
        Args:
            token: JWT token
            
        Returns:
            Token payload
        """
        try:
            return jwt.decode(token, options={"verify_signature": False})
        except jwt.InvalidTokenError:
            return None


class SecurityMiddleware:
    """
    Security middleware manager with enhanced protection
    """
    
    @staticmethod
    def setup_security_headers(app: Flask) -> None:
        """Setup comprehensive security headers"""
        
        @app.after_request
        def add_security_headers(response):
            # Basic security headers
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
            
            # HSTS - force HTTPS
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'
            
            # Content Security Policy
            csp = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: https:; "
                "font-src 'self' https:; "
                "connect-src 'self' https:; "
                "frame-ancestors 'none';"
            )
            response.headers['Content-Security-Policy'] = csp
            
            # Remove server information
            response.headers['Server'] = 'Pythonus'
            
            return response
    
    @staticmethod
    def setup_rate_limiting(app: Flask, window_ms: int = 900000, max_requests: int = 100) -> None:
        """Setup Redis-based rate limiting"""
        import redis
        
        try:
            redis_client = redis.from_url('redis://localhost:6379')
            
            @app.before_request
            def rate_limit():
                client_ip = request.remote_addr
                key = f"rate_limit:{client_ip}"
                
                try:
                    # Get current count
                    count = redis_client.get(key)
                    if count is None:
                        # First request
                        redis_client.setex(key, window_ms // 1000, 1)
                    else:
                        count = int(count)
                        if count >= max_requests:
                            return jsonify({
                                'error': 'Rate limit exceeded',
                                'retry_after': redis_client.ttl(key)
                            }), 429
                        else:
                            redis_client.incr(key)
                            
                except redis.RedisError:
                    # Fallback to in-memory if Redis fails
                    pass
                    
        except Exception:
            # Fallback to in-memory rate limiting
            request_counts = {}
            
            @app.before_request
            def rate_limit_fallback():
                nonlocal request_counts
                client_ip = request.remote_addr
                now = datetime.utcnow()
                
                # Clean old entries
                request_counts = {ip: (count, time) for ip, (count, time) in request_counts.items() 
                               if (now - time).total_seconds() < window_ms / 1000}
                
                if client_ip in request_counts:
                    count, time = request_counts[client_ip]
                    if count >= max_requests:
                        return jsonify(error="Rate limit exceeded"), 429
                    request_counts[client_ip] = (count + 1, time)
                else:
                    request_counts[client_ip] = (1, now)


class SecurityManager:
    """
    Security manager using OOP principles
    """
    
    def __init__(self):
        """Initialize security manager"""
        self.password_manager: Optional[PasswordManager] = None
        self.jwt_manager: Optional[JWTManager] = None
        self.middleware = SecurityMiddleware()
    
    def setup_security(self, app: Flask) -> None:
        """
        Setup security for Flask app
        
        Args:
            app: Flask application
        """
        self.middleware.setup_security_headers(app)
        self.middleware.setup_rate_limiting(app)
    
    def setup_password_manager(self, rounds: int = 12) -> None:
        """Setup password manager"""
        self.password_manager = PasswordManager(rounds)
    
    def setup_jwt_manager(self, secret_key: str, access_expires: str, refresh_expires: str) -> None:
        """Setup JWT manager"""
        self.jwt_manager = JWTManager(secret_key, access_expires, refresh_expires)
    
    def get_password_manager(self) -> PasswordManager:
        """Get password manager"""
        if not self.password_manager:
            raise RuntimeError("Password manager not initialized")
        return self.password_manager
    
    def get_jwt_manager(self) -> JWTManager:
        """Get JWT manager"""
        if not self.jwt_manager:
            raise RuntimeError("JWT manager not initialized")
        return self.jwt_manager


def require_auth(f):
    """
    Authentication decorator
    
    Args:
        f: Function to decorate
        
    Returns:
        Decorated function
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'No token provided'}), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        # Get JWT manager from app context
        jwt_manager = request.app.config.get('JWT_MANAGER')
        if not jwt_manager:
            return jsonify({'error': 'JWT manager not configured'}), 500
        
        payload = jwt_manager.verify_token(token)
        if not payload:
            return jsonify({'error': 'Invalid token'}), 401
        
        # Add user info to request
        request.user = payload
        return f(*args, **kwargs)
    
    return decorated_function


def require_role(required_role: str):
    """
    Role-based authorization decorator
    
    Args:
        required_role: Required role
        
    Returns:
        Decorator function
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not hasattr(request, 'user'):
                return jsonify({'error': 'Authentication required'}), 401
            
            user_role = request.user.get('role')
            if user_role != required_role and user_role != 'admin':
                return jsonify({'error': 'Insufficient permissions'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator 