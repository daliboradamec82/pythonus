"""
Database management using OOP principles
"""

from typing import Optional, Dict, Any
from abc import ABC, abstractmethod
import redis
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection


class DatabaseConnection(ABC):
    """
    Abstract base class for database connections
    """
    
    @abstractmethod
    def connect(self) -> None:
        """Connect to database"""
        pass
    
    @abstractmethod
    def disconnect(self) -> None:
        """Disconnect from database"""
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if connected to database"""
        pass


class MongoDBConnection(DatabaseConnection):
    """
    MongoDB connection manager
    """
    
    def __init__(self, uri: str, database_name: str):
        """
        Initialize MongoDB connection
        
        Args:
            uri: MongoDB connection URI
            database_name: Database name
        """
        self.uri = uri
        self.database_name = database_name
        self.client: Optional[MongoClient] = None
        self.database: Optional[Database] = None
    
    def connect(self) -> None:
        """Connect to MongoDB"""
        try:
            self.client = MongoClient(self.uri)
            self.database = self.client[self.database_name]
            # Test connection
            self.client.admin.command('ping')
            print(f"Connected to MongoDB: {self.database_name}")
        except Exception as e:
            print(f"Failed to connect to MongoDB: {e}")
            # Don't raise exception for now, just log
            pass
    
    def disconnect(self) -> None:
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()
            print("Disconnected from MongoDB")
    
    def is_connected(self) -> bool:
        """Check if connected to MongoDB"""
        try:
            if self.client:
                self.client.admin.command('ping')
                return True
        except:
            pass
        return False
    
    def get_database(self) -> Database:
        """Get database instance"""
        if self.database is None:
            raise ConnectionError("Not connected to MongoDB")
        return self.database
    
    def get_collection(self, collection_name: str) -> Collection:
        """Get collection instance"""
        return self.get_database()[collection_name]


class RedisConnection(DatabaseConnection):
    """
    Redis connection manager
    """
    
    def __init__(self, url: str):
        """
        Initialize Redis connection
        
        Args:
            url: Redis connection URL
        """
        self.url = url
        self.client: Optional[redis.Redis] = None
    
    def connect(self) -> None:
        """Connect to Redis"""
        try:
            self.client = redis.from_url(self.url)
            # Test connection
            self.client.ping()
            print("Connected to Redis")
        except Exception as e:
            print(f"Failed to connect to Redis: {e}")
            # Don't raise exception for now, just log
            pass
    
    def disconnect(self) -> None:
        """Disconnect from Redis"""
        if self.client:
            self.client.close()
            print("Disconnected from Redis")
    
    def is_connected(self) -> bool:
        """Check if connected to Redis"""
        try:
            if self.client:
                self.client.ping()
                return True
        except:
            pass
        return False
    
    def get_client(self) -> redis.Redis:
        """Get Redis client"""
        if not self.client:
            raise ConnectionError("Not connected to Redis")
        return self.client


class DatabaseManager:
    """
    Database manager using OOP principles
    """
    
    def __init__(self):
        """Initialize database manager"""
        self.mongodb: Optional[MongoDBConnection] = None
        self.redis: Optional[RedisConnection] = None
        self._connections: Dict[str, DatabaseConnection] = {}
    
    def connect(self, config) -> None:
        """
        Connect to databases
        
        Args:
            config: Database configuration object
        """
        # Connect to MongoDB
        self.mongodb = MongoDBConnection(
            uri=config.uri,
            database_name=config.name
        )
        self.mongodb.connect()
        self._connections['mongodb'] = self.mongodb
        
        # Connect to Redis
        self.redis = RedisConnection(
            url=getattr(config, 'redis_url', 'redis://localhost:6379')
        )
        self.redis.connect()
        self._connections['redis'] = self.redis
    
    def disconnect(self) -> None:
        """Disconnect from all databases"""
        for connection in self._connections.values():
            connection.disconnect()
        self._connections.clear()
    
    def get_mongodb(self) -> MongoDBConnection:
        """Get MongoDB connection"""
        if not self.mongodb:
            raise ConnectionError("MongoDB not connected")
        return self.mongodb
    
    def get_redis(self) -> RedisConnection:
        """Get Redis connection"""
        if not self.redis:
            raise ConnectionError("Redis not connected")
        return self.redis
    
    def is_connected(self) -> bool:
        """Check if all databases are connected"""
        return all(conn.is_connected() for conn in self._connections.values())
    
    def health_check(self) -> Dict[str, bool]:
        """Health check for all databases"""
        return {
            'mongodb': self.mongodb.is_connected() if self.mongodb else False,
            'redis': self.redis.is_connected() if self.redis else False
        } 