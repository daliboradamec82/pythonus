"""
Monitoring and health checks
"""

import time
import psutil
import threading
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from flask import Flask, jsonify, request
import redis
from pymongo import MongoClient


class HealthChecker:
    """
    Health check manager
    """
    
    def __init__(self):
        """Initialize health checker"""
        self.start_time = datetime.utcnow()
        self.request_count = 0
        self.error_count = 0
        self.response_times = []
        self.lock = threading.Lock()
    
    def record_request(self, response_time: float, is_error: bool = False) -> None:
        """
        Record request metrics
        
        Args:
            response_time: Response time in seconds
            is_error: Whether the request resulted in an error
        """
        with self.lock:
            self.request_count += 1
            if is_error:
                self.error_count += 1
            
            # Keep only last 1000 response times
            self.response_times.append(response_time)
            if len(self.response_times) > 1000:
                self.response_times.pop(0)
    
    def get_uptime(self) -> float:
        """Get application uptime in seconds"""
        return (datetime.utcnow() - self.start_time).total_seconds()
    
    def get_error_rate(self) -> float:
        """Get error rate percentage"""
        if self.request_count == 0:
            return 0.0
        return (self.error_count / self.request_count) * 100
    
    def get_average_response_time(self) -> float:
        """Get average response time"""
        if not self.response_times:
            return 0.0
        return sum(self.response_times) / len(self.response_times)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get all metrics"""
        return {
            'uptime_seconds': self.get_uptime(),
            'total_requests': self.request_count,
            'error_count': self.error_count,
            'error_rate_percent': self.get_error_rate(),
            'average_response_time_ms': self.get_average_response_time() * 1000,
            'start_time': self.start_time.isoformat()
        }


class DatabaseHealthChecker:
    """
    Database health checker
    """
    
    def __init__(self, mongodb_uri: str, redis_url: str):
        """
        Initialize database health checker
        
        Args:
            mongodb_uri: MongoDB connection URI
            redis_url: Redis connection URL
        """
        self.mongodb_uri = mongodb_uri
        self.redis_url = redis_url
    
    def check_mongodb(self) -> Dict[str, Any]:
        """
        Check MongoDB health
        
        Returns:
            MongoDB health status
        """
        try:
            client = MongoClient(self.mongodb_uri, serverSelectionTimeoutMS=5000)
            # Test connection
            client.admin.command('ping')
            
            # Get database info
            db = client.get_database()
            stats = db.command('dbStats')
            
            return {
                'status': 'healthy',
                'connection': 'ok',
                'collections': stats.get('collections', 0),
                'data_size_mb': round(stats.get('dataSize', 0) / 1024 / 1024, 2),
                'storage_size_mb': round(stats.get('storageSize', 0) / 1024 / 1024, 2)
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'connection': 'failed',
                'error': str(e)
            }
    
    def check_redis(self) -> Dict[str, Any]:
        """
        Check Redis health
        
        Returns:
            Redis health status
        """
        try:
            client = redis.from_url(self.redis_url)
            # Test connection
            client.ping()
            
            # Get Redis info
            info = client.info()
            
            return {
                'status': 'healthy',
                'connection': 'ok',
                'used_memory_mb': round(info.get('used_memory', 0) / 1024 / 1024, 2),
                'connected_clients': info.get('connected_clients', 0),
                'total_commands_processed': info.get('total_commands_processed', 0)
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'connection': 'failed',
                'error': str(e)
            }


class SystemMonitor:
    """
    System resource monitor
    """
    
    def __init__(self):
        """Initialize system monitor"""
        pass
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """
        Get system metrics
        
        Returns:
            System metrics
        """
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk = psutil.disk_usage('/')
            
            # Network I/O
            network = psutil.net_io_counters()
            
            return {
                'cpu_percent': cpu_percent,
                'memory': {
                    'total_gb': round(memory.total / 1024 / 1024 / 1024, 2),
                    'available_gb': round(memory.available / 1024 / 1024 / 1024, 2),
                    'used_percent': memory.percent
                },
                'disk': {
                    'total_gb': round(disk.total / 1024 / 1024 / 1024, 2),
                    'free_gb': round(disk.free / 1024 / 1024 / 1024, 2),
                    'used_percent': round((disk.used / disk.total) * 100, 2)
                },
                'network': {
                    'bytes_sent_mb': round(network.bytes_sent / 1024 / 1024, 2),
                    'bytes_recv_mb': round(network.bytes_recv / 1024 / 1024, 2)
                }
            }
        except Exception as e:
            return {
                'error': str(e)
            }


class MonitoringMiddleware:
    """
    Monitoring middleware for Flask
    """
    
    def __init__(self, health_checker: HealthChecker):
        """
        Initialize monitoring middleware
        
        Args:
            health_checker: Health checker instance
        """
        self.health_checker = health_checker
    
    def setup_monitoring_middleware(self, app: Flask) -> None:
        """
        Setup monitoring middleware for Flask app
        
        Args:
            app: Flask application
        """
        @app.before_request
        def start_timer():
            request.start_time = time.time()
        
        @app.after_request
        def record_metrics(response):
            if hasattr(request, 'start_time'):
                response_time = time.time() - request.start_time
                is_error = response.status_code >= 400
                self.health_checker.record_request(response_time, is_error)
            return response


class HealthController:
    """
    Health check controller
    """
    
    def __init__(self, health_checker: HealthChecker, db_checker: DatabaseHealthChecker, system_monitor: SystemMonitor):
        """
        Initialize health controller
        
        Args:
            health_checker: Health checker instance
            db_checker: Database health checker instance
            system_monitor: System monitor instance
        """
        self.health_checker = health_checker
        self.db_checker = db_checker
        self.system_monitor = system_monitor
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get comprehensive health status
        
        Returns:
            Health status
        """
        # Application metrics
        app_metrics = self.health_checker.get_metrics()
        
        # Database health
        mongodb_health = self.db_checker.check_mongodb()
        redis_health = self.db_checker.check_redis()
        
        # System metrics
        system_metrics = self.system_monitor.get_system_metrics()
        
        # Overall status
        overall_status = 'healthy'
        if (mongodb_health['status'] == 'unhealthy' or 
            redis_health['status'] == 'unhealthy' or
            app_metrics['error_rate_percent'] > 10):
            overall_status = 'unhealthy'
        
        return {
            'status': overall_status,
            'timestamp': datetime.utcnow().isoformat(),
            'application': app_metrics,
            'databases': {
                'mongodb': mongodb_health,
                'redis': redis_health
            },
            'system': system_metrics
        }
    
    def get_ready_status(self) -> Dict[str, Any]:
        """
        Get readiness status (for Kubernetes)
        
        Returns:
            Readiness status
        """
        mongodb_health = self.db_checker.check_mongodb()
        redis_health = self.db_checker.check_redis()
        
        is_ready = (mongodb_health['status'] == 'healthy' and 
                   redis_health['status'] == 'healthy')
        
        return {
            'ready': is_ready,
            'timestamp': datetime.utcnow().isoformat(),
            'databases': {
                'mongodb': mongodb_health['status'],
                'redis': redis_health['status']
            }
        }
    
    def get_live_status(self) -> Dict[str, Any]:
        """
        Get liveness status (for Kubernetes)
        
        Returns:
            Liveness status
        """
        return {
            'alive': True,
            'timestamp': datetime.utcnow().isoformat(),
            'uptime_seconds': self.health_checker.get_uptime()
        } 