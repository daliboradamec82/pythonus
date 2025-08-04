"""
Middleware management using OOP principles
"""

from typing import Dict, Any
from flask import Flask, request, jsonify
from core.security import SecurityMiddleware


class MiddlewareManager:
    """
    Middleware manager using OOP principles
    """
    
    def __init__(self):
        """Initialize middleware manager"""
        self.middlewares: Dict[str, Any] = {}
    
    def setup_middleware(self, app: Flask) -> None:
        """
        Setup all middleware for Flask app
        
        Args:
            app: Flask application
        """
        self._setup_security_middleware(app)
        self._setup_cors_middleware(app)
        self._setup_error_middleware(app)
        self._setup_logging_middleware(app)
    
    def _setup_security_middleware(self, app: Flask) -> None:
        """Setup security middleware"""
        SecurityMiddleware.setup_security_headers(app)
        SecurityMiddleware.setup_rate_limiting(app)
    
    def _setup_cors_middleware(self, app: Flask) -> None:
        """Setup CORS middleware"""
        from flask_cors import CORS
        
        CORS(app, 
             origins=["http://localhost:3000", "http://localhost:4200"],
             supports_credentials=True)
    
    def _setup_error_middleware(self, app: Flask) -> None:
        """Setup error handling middleware"""
        
        @app.errorhandler(404)
        def not_found(error):
            return jsonify({
                'status': 'error',
                'message': 'Resource not found',
                'error': '404'
            }), 404
        
        @app.errorhandler(500)
        def internal_error(error):
            return jsonify({
                'status': 'error',
                'message': 'Internal server error',
                'error': '500'
            }), 500
        
        @app.errorhandler(400)
        def bad_request(error):
            return jsonify({
                'status': 'error',
                'message': 'Bad request',
                'error': '400'
            }), 400
    
    def _setup_logging_middleware(self, app: Flask) -> None:
        """Setup logging middleware"""
        
        @app.before_request
        def log_request():
            print(f"[INFO] {request.method} {request.path} from {request.remote_addr}")
        
        @app.after_request
        def log_response(response):
            print(f"[INFO] {response.status_code} for {request.method} {request.path}")
            return response 