"""
Authentication controller using OOP principles
"""

from typing import Dict, Any, Optional
from flask import request, jsonify
from controllers.base_controller import BaseController
from models.user import User, UserManager
from core.security import PasswordManager, JWTManager
from core.validation import ValidationManager
from core.caching import CacheManager


class AuthController(BaseController):
    """
    Authentication controller class
    """
    
    def __init__(self, user_manager: UserManager, password_manager: PasswordManager, jwt_manager: JWTManager, 
                 validation_manager: ValidationManager = None, cache_manager: CacheManager = None):
        """
        Initialize auth controller
        
        Args:
            user_manager: User manager instance
            password_manager: Password manager instance
            jwt_manager: JWT manager instance
            validation_manager: Validation manager instance
            cache_manager: Cache manager instance
        """
        self.user_manager = user_manager
        self.password_manager = password_manager
        self.jwt_manager = jwt_manager
        self.validation_manager = validation_manager
        self.cache_manager = cache_manager
    
    def get(self, id_value: str = None) -> Dict[str, Any]:
        """Handle GET request - get current user"""
        if not id_value:
            return self.get_current_user()
        else:
            return self.get_user_by_id(id_value)
    
    def post(self) -> Dict[str, Any]:
        """Handle POST request - register or login"""
        data = self.get_request_data()
        action = data.get('action', 'login')
        
        if action == 'register':
            return self.register(data)
        elif action == 'login':
            return self.login(data)
        elif action == 'refresh':
            return self.refresh_token(data)
        else:
            return self.error_response("Invalid action", 400)
    
    def put(self, id_value: str) -> Dict[str, Any]:
        """Handle PUT request - update user"""
        return self.update_user(id_value)
    
    def delete(self, id_value: str) -> Dict[str, Any]:
        """Handle DELETE request - logout"""
        return self.logout()
    
    def register(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Register new user with enhanced validation
        
        Args:
            data: Registration data
            
        Returns:
            Registration response
        """
        try:
            # Enhanced validation using ValidationManager
            if self.validation_manager:
                # Sanitize input
                sanitized_data = self.validation_manager.sanitize_input(data)
                
                # Validate registration data
                validated_data = self.validation_manager.validate_user_registration(sanitized_data)
                data = validated_data
            else:
                # Fallback validation
                required_fields = ['username', 'email', 'password']
                validation_error = self.validate_required_fields(data, required_fields)
                if validation_error:
                    return self.error_response(validation_error, 400)
        
        except Exception as e:
            return self.error_response(f"Validation error: {str(e)}", 422)
        
        # Check if user already exists
        if self.user_manager.get_by_email(data['email']):
            return self.error_response("User with this email already exists", 409)
        
        if self.user_manager.get_by_username(data['username']):
            return self.error_response("User with this username already exists", 409)
        
        # Create new user
        try:
            user = User(
                username=data['username'],
                email=data['email'],
                password=self.password_manager.hash_password(data['password']),
                role=data.get('role', 'user')
            )
            
            created_user = self.user_manager.create(user)
            
            # Generate tokens
            access_token = self.jwt_manager.create_access_token(
                created_user.get_id(),
                created_user.username,
                created_user.role
            )
            refresh_token = self.jwt_manager.create_refresh_token(created_user.get_id())
            
            # Cache user data
            if self.cache_manager:
                user_cache_key = f"user:{created_user.get_id()}"
                self.cache_manager.set(user_cache_key, created_user.get_public_data(), ttl=1800)
            
            return self.success_response({
                'user': created_user.get_public_data(),
                'access_token': access_token,
                'refresh_token': refresh_token
            })
            
        except Exception as e:
            return self.error_response(f"Registration failed: {str(e)}", 500)
    
    def login(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Login user with enhanced validation
        
        Args:
            data: Login data
            
        Returns:
            Login response
        """
        try:
            # Enhanced validation
            if self.validation_manager:
                sanitized_data = self.validation_manager.sanitize_input(data)
                validated_data = self.validation_manager.validate_user_login(sanitized_data)
                data = validated_data
            else:
                # Fallback validation
                required_fields = ['username', 'password']
                validation_error = self.validate_required_fields(data, required_fields)
                if validation_error:
                    return self.error_response(validation_error, 400)
        
        except Exception as e:
            return self.error_response(f"Validation error: {str(e)}", 422)
        
        # Find user by username or email
        login_identifier = data.get('username') or data.get('email')
        if not login_identifier:
            return self.error_response("Username or email is required", 400)
        
        user = self.user_manager.get_by_username(login_identifier)
        if not user:
            user = self.user_manager.get_by_email(login_identifier)
        
        if not user:
            return self.error_response("Invalid credentials", 401)
        
        # Verify password
        if not self.password_manager.verify_password(data['password'], user.password):
            return self.error_response("Invalid credentials", 401)
        
        # Generate tokens
        access_token = self.jwt_manager.create_access_token(
            user.get_id(),
            user.username,
            user.role
        )
        refresh_token = self.jwt_manager.create_refresh_token(user.get_id())
        
        # Cache user data
        if self.cache_manager:
            user_cache_key = f"user:{user.get_id()}"
            self.cache_manager.set(user_cache_key, user.get_public_data(), ttl=1800)
        
        return self.success_response({
            'user': user.get_public_data(),
            'access_token': access_token,
            'refresh_token': refresh_token
        })
    
    def refresh_token(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Refresh access token
        
        Args:
            data: Refresh data
            
        Returns:
            Refresh response
        """
        refresh_token = data.get('refresh_token')
        if not refresh_token:
            return self.error_response("Refresh token is required", 400)
        
        # Verify refresh token
        payload = self.jwt_manager.verify_token(refresh_token)
        if not payload or payload.get('type') != 'refresh':
            return self.error_response("Invalid refresh token", 401)
        
        # Get user
        user = self.user_manager.get_by_id(payload['user_id'])
        if not user:
            return self.error_response("User not found", 404)
        
        # Generate new access token
        access_token = self.jwt_manager.create_access_token(
            user.get_id(),
            user.username,
            user.role
        )
        
        return self.success_response({
            'access_token': access_token
        }, "Token refreshed successfully")
    
    def get_current_user(self) -> Dict[str, Any]:
        """Get current user from token"""
        token = request.headers.get('Authorization')
        if not token or not token.startswith('Bearer '):
            return self.error_response("No token provided", 401)
        
        token = token[7:]  # Remove 'Bearer ' prefix
        
        # Verify token
        payload = self.jwt_manager.verify_token(token)
        if not payload:
            return self.error_response("Invalid token", 401)
        
        # Get user
        user = self.user_manager.get_by_id(payload['user_id'])
        if not user:
            return self.error_response("User not found", 404)
        
        return self.success_response({
            'user': user.get_public_data()
        })
    
    def get_user_by_id(self, id_value: str) -> Dict[str, Any]:
        """Get user by ID"""
        user = self.user_manager.get_by_id(id_value)
        if not user:
            return self.error_response("User not found", 404)
        
        return self.success_response({
            'user': user.get_public_data()
        })
    
    def update_user(self, id_value: str) -> Dict[str, Any]:
        """Update user"""
        data = self.get_request_data()
        
        user = self.user_manager.get_by_id(id_value)
        if not user:
            return self.error_response("User not found", 404)
        
        # Update user fields
        if 'username' in data:
            user.username = data['username']
        if 'email' in data:
            user.email = data['email']
        if 'password' in data:
            user.password = self.password_manager.hash_password(data['password'])
        if 'role' in data:
            user.role = data['role']
        
        # Validate user
        if not user.validate():
            return self.error_response("Invalid user data", 400)
        
        # Update user
        updated_user = self.user_manager.update(id_value, user)
        if not updated_user:
            return self.error_response("Failed to update user", 500)
        
        return self.success_response({
            'user': updated_user.get_public_data()
        }, "User updated successfully")
    
    def logout(self) -> Dict[str, Any]:
        """Logout user"""
        # In a real application, you might want to blacklist the token
        return self.success_response(message="Logout successful")
    
    def change_role(self, id_value: str, new_role: str) -> Dict[str, Any]:
        """
        Change user role
        
        Args:
            id_value: User ID
            new_role: New role
            
        Returns:
            Role change response
        """
        if new_role not in ['user', 'admin', 'superAdmin']:
            return self.error_response("Invalid role", 400)
        
        success = self.user_manager.update_role(id_value, new_role)
        if not success:
            return self.error_response("Failed to update role", 500)
        
        return self.success_response(message="Role updated successfully") 