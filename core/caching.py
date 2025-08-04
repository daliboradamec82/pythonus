"""
Caching system using Redis
"""

import json
import hashlib
from typing import Any, Optional, Dict, List
from datetime import datetime, timedelta
import redis
from functools import wraps
from flask import request, jsonify


class CacheManager:
    """
    Cache manager using Redis for improved performance
    """
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        """
        Initialize cache manager
        
        Args:
            redis_url: Redis connection URL
        """
        self.redis_url = redis_url
        self.redis_client = None
        self._connect()
    
    def _connect(self) -> None:
        """Connect to Redis"""
        try:
            self.redis_client = redis.from_url(self.redis_url)
            # Test connection
            self.redis_client.ping()
        except Exception as e:
            print(f"Failed to connect to Redis: {e}")
            self.redis_client = None
    
    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """
        Generate cache key from arguments
        
        Args:
            prefix: Key prefix
            *args: Positional arguments
            **kwargs: Keyword arguments
            
        Returns:
            Cache key
        """
        # Create a hash of the arguments
        key_data = f"{prefix}:{str(args)}:{str(sorted(kwargs.items()))}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        if not self.redis_client:
            return None
        
        try:
            value = self.redis_client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            print(f"Cache get error: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """
        Set value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds
            
        Returns:
            True if successful
        """
        if not self.redis_client:
            return False
        
        try:
            serialized_value = json.dumps(value)
            return self.redis_client.setex(key, ttl, serialized_value)
        except Exception as e:
            print(f"Cache set error: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """
        Delete value from cache
        
        Args:
            key: Cache key
            
        Returns:
            True if successful
        """
        if not self.redis_client:
            return False
        
        try:
            return bool(self.redis_client.delete(key))
        except Exception as e:
            print(f"Cache delete error: {e}")
            return False
    
    def clear_pattern(self, pattern: str) -> int:
        """
        Clear all keys matching pattern
        
        Args:
            pattern: Key pattern (e.g., "user:*")
            
        Returns:
            Number of deleted keys
        """
        if not self.redis_client:
            return 0
        
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                return self.redis_client.delete(*keys)
            return 0
        except Exception as e:
            print(f"Cache clear pattern error: {e}")
            return 0
    
    def cache(self, prefix: str, ttl: int = 3600):
        """
        Cache decorator for functions
        
        Args:
            prefix: Cache key prefix
            ttl: Time to live in seconds
            
        Returns:
            Decorator function
        """
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Generate cache key
                cache_key = self._generate_key(prefix, *args, **kwargs)
                
                # Try to get from cache
                cached_result = self.get(cache_key)
                if cached_result is not None:
                    return cached_result
                
                # Execute function
                result = func(*args, **kwargs)
                
                # Cache result
                self.set(cache_key, result, ttl)
                
                return result
            return wrapper
        return decorator


class UserCache:
    """
    User-specific caching operations
    """
    
    def __init__(self, cache_manager: CacheManager):
        """
        Initialize user cache
        
        Args:
            cache_manager: Cache manager instance
        """
        self.cache_manager = cache_manager
    
    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get user from cache
        
        Args:
            user_id: User ID
            
        Returns:
            User data or None
        """
        return self.cache_manager.get(f"user:{user_id}")
    
    def set_user(self, user_id: str, user_data: Dict[str, Any], ttl: int = 1800) -> bool:
        """
        Cache user data
        
        Args:
            user_id: User ID
            user_data: User data
            ttl: Time to live in seconds
            
        Returns:
            True if successful
        """
        return self.cache_manager.set(f"user:{user_id}", user_data, ttl)
    
    def delete_user(self, user_id: str) -> bool:
        """
        Delete user from cache
        
        Args:
            user_id: User ID
            
        Returns:
            True if successful
        """
        return self.cache_manager.delete(f"user:{user_id}")
    
    def clear_user_cache(self) -> int:
        """
        Clear all user cache
        
        Returns:
            Number of deleted keys
        """
        return self.cache_manager.clear_pattern("user:*")


class PositionCache:
    """
    Position-specific caching operations
    """
    
    def __init__(self, cache_manager: CacheManager):
        """
        Initialize position cache
        
        Args:
            cache_manager: Cache manager instance
        """
        self.cache_manager = cache_manager
    
    def get_positions(self, page: int = 1, limit: int = 10) -> Optional[List[Dict[str, Any]]]:
        """
        Get positions from cache
        
        Args:
            page: Page number
            limit: Items per page
            
        Returns:
            Positions data or None
        """
        return self.cache_manager.get(f"positions:{page}:{limit}")
    
    def set_positions(self, page: int, limit: int, positions: List[Dict[str, Any]], ttl: int = 900) -> bool:
        """
        Cache positions data
        
        Args:
            page: Page number
            limit: Items per page
            positions: Positions data
            ttl: Time to live in seconds
            
        Returns:
            True if successful
        """
        return self.cache_manager.set(f"positions:{page}:{limit}", positions, ttl)
    
    def delete_positions(self, page: int, limit: int) -> bool:
        """
        Delete positions from cache
        
        Args:
            page: Page number
            limit: Items per page
            
        Returns:
            True if successful
        """
        return self.cache_manager.delete(f"positions:{page}:{limit}")
    
    def clear_positions_cache(self) -> int:
        """
        Clear all positions cache
        
        Returns:
            Number of deleted keys
        """
        return self.cache_manager.clear_pattern("positions:*")


class CacheMiddleware:
    """
    Cache middleware for Flask
    """
    
    def __init__(self, cache_manager: CacheManager):
        """
        Initialize cache middleware
        
        Args:
            cache_manager: Cache manager instance
        """
        self.cache_manager = cache_manager
    
    def setup_cache_middleware(self, app):
        """
        Setup cache middleware for Flask app
        
        Args:
            app: Flask application
        """
        @app.before_request
        def check_cache():
            # Skip cache for non-GET requests
            if request.method != 'GET':
                return
            
            # Skip cache for authenticated requests
            if request.headers.get('Authorization'):
                return
            
            # Generate cache key
            cache_key = f"http:{request.path}:{request.query_string.decode()}"
            
            # Try to get from cache
            cached_response = self.cache_manager.get(cache_key)
            if cached_response:
                return jsonify(cached_response)
        
        @app.after_request
        def cache_response(response):
            # Only cache successful GET responses
            if (request.method == 'GET' and 
                response.status_code == 200 and 
                not request.headers.get('Authorization')):
                
                cache_key = f"http:{request.path}:{request.query_string.decode()}"
                
                try:
                    response_data = response.get_json()
                    if response_data:
                        self.cache_manager.set(cache_key, response_data, ttl=300)
                except Exception:
                    pass
            
            return response 