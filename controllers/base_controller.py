"""
Base controller using OOP principles
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from flask import request, jsonify
from flask_restful import Resource


class BaseController(ABC):
    """
    Abstract base controller class
    """
    
    def __init__(self):
        """Initialize base controller"""
        pass
    
    @abstractmethod
    def get(self, id_value: str = None) -> Dict[str, Any]:
        """
        Handle GET request
        
        Args:
            id_value: Resource ID
            
        Returns:
            Response data
        """
        pass
    
    @abstractmethod
    def post(self) -> Dict[str, Any]:
        """
        Handle POST request
        
        Returns:
            Response data
        """
        pass
    
    @abstractmethod
    def put(self, id_value: str) -> Dict[str, Any]:
        """
        Handle PUT request
        
        Args:
            id_value: Resource ID
            
        Returns:
            Response data
        """
        pass
    
    @abstractmethod
    def delete(self, id_value: str) -> Dict[str, Any]:
        """
        Handle DELETE request
        
        Args:
            id_value: Resource ID
            
        Returns:
            Response data
        """
        pass
    
    def get_request_data(self) -> Dict[str, Any]:
        """Get request data"""
        return request.get_json() or {}
    
    def get_query_params(self) -> Dict[str, Any]:
        """Get query parameters"""
        return dict(request.args)
    
    def success_response(self, data: Any = None, message: str = "Success") -> Dict[str, Any]:
        """Create success response"""
        response = {
            'status': 'success',
            'message': message
        }
        
        if data is not None:
            response['data'] = data
        
        return response
    
    def error_response(self, message: str, status_code: int = 400) -> Dict[str, Any]:
        """Create error response"""
        return {
            'status': 'error',
            'message': message,
            'status_code': status_code
        }
    
    def validate_required_fields(self, data: Dict[str, Any], required_fields: List[str]) -> Optional[str]:
        """
        Validate required fields
        
        Args:
            data: Request data
            required_fields: List of required fields
            
        Returns:
            Error message if validation fails, None otherwise
        """
        for field in required_fields:
            if field not in data or not data[field]:
                return f"Field '{field}' is required"
        return None


class BaseResource(Resource):
    """
    Base Flask-RESTful resource class
    """
    
    def __init__(self, controller: BaseController):
        """
        Initialize base resource
        
        Args:
            controller: Controller instance
        """
        self.controller = controller
    
    def get(self, id_value: str = None):
        """Handle GET request"""
        try:
            result = self.controller.get(id_value)
            return result, 200
        except Exception as e:
            return self.controller.error_response(str(e), 500), 500
    
    def post(self):
        """Handle POST request"""
        try:
            result = self.controller.post()
            return result, 201
        except Exception as e:
            return self.controller.error_response(str(e), 500), 500
    
    def put(self, id_value: str):
        """Handle PUT request"""
        try:
            result = self.controller.put(id_value)
            return result, 200
        except Exception as e:
            return self.controller.error_response(str(e), 500), 500
    
    def delete(self, id_value: str):
        """Handle DELETE request"""
        try:
            result = self.controller.delete(id_value)
            return result, 200
        except Exception as e:
            return self.controller.error_response(str(e), 500), 500 