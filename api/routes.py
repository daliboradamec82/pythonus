"""
Route management using OOP principles
"""

from typing import Dict, Any
from flask import Flask
from flask_restful import Api, Resource
from controllers.auth_controller import AuthController
from controllers.base_controller import BaseResource
from models.user import UserManager
from core.security import PasswordManager, JWTManager


class RouteManager:
    """
    Route manager using OOP principles
    """
    
    def __init__(self):
        """Initialize route manager"""
        self.api = None
        self.controllers: Dict[str, Any] = {}
    
    def register_routes(self, app: Flask, database_manager=None, validation_manager=None, cache_manager=None) -> None:
        """
        Register all routes with Flask app
        
        Args:
            app: Flask application
            database_manager: Database manager instance
            validation_manager: Validation manager instance
            cache_manager: Cache manager instance
        """
        self.api = Api(app)
        
        # Initialize managers
        user_manager = UserManager()
        
        # Set collection for user manager if database is available
        if database_manager and database_manager.mongodb:
            try:
                print("Attempting to connect to MongoDB...")
                print(f"Database manager: {database_manager}")
                print(f"MongoDB connection: {database_manager.mongodb}")
                print(f"MongoDB is connected: {database_manager.mongodb.is_connected()}")
                
                collection = database_manager.mongodb.get_collection('users')
                print(f"Collection obtained: {collection}")
                user_manager.set_collection(collection)
                print("Successfully set collection for UserManager")
            except Exception as e:
                print(f"Failed to set collection for UserManager: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("Database manager or MongoDB not available")
            print(f"Database manager: {database_manager}")
            if database_manager:
                print(f"MongoDB: {database_manager.mongodb}")
        
        password_manager = PasswordManager()
        jwt_manager = JWTManager(
            secret_key="your-super-secret-jwt-key-that-is-at-least-32-characters-long-for-security",
            access_token_expires="1h",
            refresh_token_expires="7d"
        )
        
        # Initialize controllers with enhanced managers
        auth_controller = AuthController(
            user_manager, 
            password_manager, 
            jwt_manager,
            validation_manager=validation_manager,
            cache_manager=cache_manager
        )
        
        # Register routes
        self._register_auth_routes(auth_controller)
        self._register_user_routes(user_manager, cache_manager)
        self._register_position_routes(cache_manager)
        self._register_health_routes()
    
    def _register_auth_routes(self, auth_controller: AuthController) -> None:
        """Register authentication routes"""
        
        class AuthResource(BaseResource):
            def __init__(self):
                super().__init__(auth_controller)
        
        class AuthRegisterResource(Resource):
            def post(self):
                return auth_controller.register(auth_controller.get_request_data())
        
        class AuthLoginResource(Resource):
            def post(self):
                return auth_controller.login(auth_controller.get_request_data())
        
        class AuthRefreshResource(Resource):
            def post(self):
                return auth_controller.refresh_token(auth_controller.get_request_data())
        
        class AuthMeResource(Resource):
            def get(self):
                return auth_controller.get_current_user()
        
        # Register auth routes
        self.api.add_resource(AuthRegisterResource, '/api/auth/register')
        self.api.add_resource(AuthLoginResource, '/api/auth/login')
        self.api.add_resource(AuthRefreshResource, '/api/auth/refresh')
        self.api.add_resource(AuthMeResource, '/api/auth/me')
    
    def _register_user_routes(self, user_manager: UserManager, cache_manager) -> None:
        """Register user management routes"""
        
        class UserListResource(Resource):
            def __init__(self):
                self.user_manager = user_manager
            
            def get(self):
                """Get all users"""
                try:
                    users = self.user_manager.list()
                    user_data = [user.get_public_data() for user in users]
                    return {
                        'status': 'success',
                        'data': user_data,
                        'count': len(user_data)
                    }, 200
                except Exception as e:
                    return {'status': 'error', 'message': str(e)}, 500
        
        class UserResource(Resource):
            def __init__(self):
                self.user_manager = user_manager
            
            def get(self, user_id: str):
                """Get user by ID"""
                try:
                    user = self.user_manager.get_by_id(user_id)
                    if not user:
                        return {'status': 'error', 'message': 'User not found'}, 404
                    
                    return {
                        'status': 'success',
                        'data': user.get_public_data()
                    }, 200
                except Exception as e:
                    return {'status': 'error', 'message': str(e)}, 500
            
            def put(self, user_id: str):
                """Update user"""
                try:
                    from flask import request
                    data = request.get_json() or {}
                    
                    user = self.user_manager.get_by_id(user_id)
                    if not user:
                        return {'status': 'error', 'message': 'User not found'}, 404
                    
                    # Update user fields
                    if 'username' in data:
                        user.username = data['username']
                    if 'email' in data:
                        user.email = data['email']
                    if 'role' in data:
                        user.role = data['role']
                    
                    updated_user = self.user_manager.update(user_id, user)
                    if not updated_user:
                        return {'status': 'error', 'message': 'Failed to update user'}, 500
                    
                    return {
                        'status': 'success',
                        'data': updated_user.get_public_data()
                    }, 200
                except Exception as e:
                    return {'status': 'error', 'message': str(e)}, 500
            
            def delete(self, user_id: str):
                """Delete user"""
                try:
                    success = self.user_manager.delete(user_id)
                    if not success:
                        return {'status': 'error', 'message': 'User not found'}, 404
                    
                    return {'status': 'success', 'message': 'User deleted'}, 200
                except Exception as e:
                    return {'status': 'error', 'message': str(e)}, 500
        
        # Register user routes
        self.api.add_resource(UserListResource, '/api/users')
        self.api.add_resource(UserResource, '/api/users/<string:user_id>')
    
    def _register_position_routes(self, cache_manager) -> None:
        """Register position routes"""
        
        class PositionListResource(Resource):
            def get(self):
                """Get all positions"""
                return {
                    'status': 'success',
                    'message': 'Position routes not yet implemented',
                    'data': []
                }, 200
        
        class PositionResource(Resource):
            def get(self, position_id: str):
                """Get position by ID"""
                return {
                    'status': 'success',
                    'message': 'Position routes not yet implemented'
                }, 200
        
        # Register position routes
        self.api.add_resource(PositionListResource, '/api/positions')
        self.api.add_resource(PositionResource, '/api/positions/<string:position_id>')
    
    def _register_health_routes(self) -> None:
        """Register health check routes"""
        
        class HealthResource(Resource):
            def get(self):
                """Health check endpoint"""
                return {
                    'status': 'success',
                    'message': 'Pythonus OOP Backend is running',
                    'version': '1.0.0',
                    'environment': 'development'
                }, 200
        
        # Register health routes
        self.api.add_resource(HealthResource, '/health', '/api/health') 