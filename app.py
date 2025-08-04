#!/usr/bin/env python3
"""
Pythonus - OOP Backend API
Enterprise-grade backend system built with Object-Oriented Programming principles
"""

import os
from typing import Optional
from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

from core.config import ConfigManager
from core.database import DatabaseManager
from core.security import SecurityManager
from core.logging import LoggingManager
from core.validation import ValidationManager
from core.caching import CacheManager, CacheMiddleware
from core.monitoring import HealthChecker, DatabaseHealthChecker, SystemMonitor, MonitoringMiddleware, HealthController
from api.routes import RouteManager
from middleware.middleware_manager import MiddlewareManager


class PythonusApp:
    """
    Main application class implementing OOP principles
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the application with configuration
        
        Args:
            config_path: Path to configuration file
        """
        self.config_manager = ConfigManager(config_path)
        self.logging_manager = LoggingManager()
        self.database_manager = DatabaseManager()
        self.security_manager = SecurityManager()
        self.middleware_manager = MiddlewareManager()
        self.route_manager = RouteManager()
        
        # Initialize new components
        self.validation_manager = ValidationManager()
        self.cache_manager = CacheManager(self.config_manager._settings.REDIS_URL)
        self.cache_middleware = CacheMiddleware(self.cache_manager)
        
        # Initialize monitoring components
        self.health_checker = HealthChecker()
        self.db_health_checker = DatabaseHealthChecker(
            self.config_manager._settings.MONGODB_URI,
            self.config_manager._settings.REDIS_URL
        )
        self.system_monitor = SystemMonitor()
        self.monitoring_middleware = MonitoringMiddleware(self.health_checker)
        self.health_controller = HealthController(
            self.health_checker,
            self.db_health_checker,
            self.system_monitor
        )
        
        self.app = Flask(__name__)
        self._setup_app()
    
    def _setup_app(self) -> None:
        """Setup Flask application with all configurations"""
        # Load configuration
        self.app.config.from_object(self.config_manager.get_config())
        
        # Setup CORS
        CORS(self.app, 
             origins=self.config_manager.get_cors_origins(),
             supports_credentials=True)
        
        # Initialize managers
        self.logging_manager.setup_logging(self.app)
        self.database_manager.connect(self.config_manager.get_database_config())
        self.security_manager.setup_security(self.app)
        self.middleware_manager.setup_middleware(self.app)
        
        # Setup new components
        self.cache_middleware.setup_cache_middleware(self.app)
        self.monitoring_middleware.setup_monitoring_middleware(self.app)
        
        # Register routes with enhanced managers
        self.route_manager.register_routes(
            self.app, 
            self.database_manager,
            self.validation_manager,
            self.cache_manager
        )
        
        # Setup health check routes
        self._setup_health_routes()
        
        # Setup error handlers
        self._setup_error_handlers()
    
    def _setup_health_routes(self) -> None:
        """Setup health check routes"""
        
        @self.app.route('/health')
        def health_check():
            """Comprehensive health check"""
            return self.health_controller.get_health_status()
        
        @self.app.route('/ready')
        def ready_check():
            """Kubernetes readiness check"""
            return self.health_controller.get_ready_status()
        
        @self.app.route('/live')
        def live_check():
            """Kubernetes liveness check"""
            return self.health_controller.get_live_status()
        
        @self.app.route('/metrics')
        def metrics():
            """Application metrics"""
            return {
                'application': self.health_checker.get_metrics(),
                'system': self.system_monitor.get_system_metrics(),
                'databases': {
                    'mongodb': self.db_health_checker.check_mongodb(),
                    'redis': self.db_health_checker.check_redis()
                }
            }
    
    def _setup_error_handlers(self) -> None:
        """Setup application error handlers"""
        
        @self.app.errorhandler(404)
        def not_found(error):
            return {"error": "Resource not found"}, 404
        
        @self.app.errorhandler(500)
        def internal_error(error):
            self.logging_manager.log_error(f"Internal server error: {error}")
            return {"error": "Internal server error"}, 500
        
        @self.app.errorhandler(400)
        def bad_request(error):
            return {"error": "Bad request"}, 400
        
        @self.app.errorhandler(422)
        def validation_error(error):
            return {"error": "Validation error", "details": str(error)}, 422
    
    def run(self, host: str = "0.0.0.0", port: int = 5000, debug: bool = False) -> None:
        """
        Run the application
        
        Args:
            host: Host to bind to
            port: Port to bind to
            debug: Debug mode
        """
        self.logging_manager.log_info(f"Starting Pythonus server on {host}:{port}")
        self.app.run(host=host, port=port, debug=debug)
    
    def get_app(self) -> Flask:
        """Get Flask application instance"""
        return self.app


class ApplicationFactory:
    """
    Factory class for creating application instances
    """
    
    @staticmethod
    def create_development_app() -> PythonusApp:
        """Create development application instance"""
        return PythonusApp()
    
    @staticmethod
    def create_production_app() -> PythonusApp:
        """Create production application instance"""
        os.environ['FLASK_ENV'] = 'production'
        return PythonusApp()
    
    @staticmethod
    def create_test_app() -> PythonusApp:
        """Create test application instance"""
        os.environ['FLASK_ENV'] = 'testing'
        return PythonusApp()


def create_app() -> Flask:
    """
    Application factory function for WSGI servers
    
    Returns:
        Flask application instance
    """
    app_instance = PythonusApp()
    return app_instance.get_app()


if __name__ == "__main__":
    # Load environment variables
    load_dotenv()
    
    # Create and run application
    app = PythonusApp()
    app.run(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 5000)),
        debug=os.getenv("FLASK_ENV") == "development"
    ) 