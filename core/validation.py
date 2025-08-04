"""
Input validation using marshmallow schemas
"""

from marshmallow import Schema, fields, validate, ValidationError
from typing import Dict, Any


class UserRegistrationSchema(Schema):
    """Schema for user registration validation"""
    
    username = fields.Str(
        required=True,
        validate=[
            validate.Length(min=3, max=50),
            validate.Regexp(r'^[a-zA-Z0-9_]+$', error='Username can only contain letters, numbers and underscores')
        ],
        error_messages={
            'required': 'Username is required',
            'invalid': 'Invalid username format'
        }
    )
    
    email = fields.Email(
        required=True,
        error_messages={
            'required': 'Email is required',
            'invalid': 'Invalid email format'
        }
    )
    
    password = fields.Str(
        required=True,
        validate=[
            validate.Length(min=8, max=128),
            validate.Regexp(
                r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]',
                error='Password must contain at least one uppercase letter, one lowercase letter, one number and one special character'
            )
        ],
        error_messages={
            'required': 'Password is required',
            'invalid': 'Password does not meet security requirements'
        }
    )
    
    confirm_password = fields.Str(
        required=True,
        error_messages={
            'required': 'Password confirmation is required'
        }
    )
    
    role = fields.Str(
        validate=validate.OneOf(['user', 'admin'], error='Role must be either "user" or "admin"'),
        load_default='user'
    )


class UserLoginSchema(Schema):
    """Schema for user login validation"""
    
    # Accept either username or email
    username = fields.Str(
        required=False,
        error_messages={
            'invalid': 'Invalid username format'
        }
    )
    
    email = fields.Email(
        required=False,
        error_messages={
            'invalid': 'Invalid email format'
        }
    )
    
    password = fields.Str(
        required=True,
        error_messages={
            'required': 'Password is required'
        }
    )
    
    def validate(self, data, **kwargs):
        """Custom validation to ensure either username or email is provided"""
        if not data.get('username') and not data.get('email'):
            raise ValidationError('Either username or email is required')
        return data


class PositionSchema(Schema):
    """Schema for position validation"""
    
    title = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=100),
        error_messages={
            'required': 'Position title is required',
            'invalid': 'Title must be between 1 and 100 characters'
        }
    )
    
    description = fields.Str(
        validate=validate.Length(max=500),
        error_messages={
            'invalid': 'Description must be less than 500 characters'
        }
    )
    
    salary_min = fields.Int(
        validate=validate.Range(min=0),
        error_messages={
            'invalid': 'Minimum salary must be a positive number'
        }
    )
    
    salary_max = fields.Int(
        validate=validate.Range(min=0),
        error_messages={
            'invalid': 'Maximum salary must be a positive number'
        }
    )


class ValidationManager:
    """
    Validation manager using OOP principles
    """
    
    def __init__(self):
        """Initialize validation manager"""
        self.schemas = {
            'user_registration': UserRegistrationSchema(),
            'user_login': UserLoginSchema(),
            'position': PositionSchema()
        }
    
    def validate_user_registration(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate user registration data
        
        Args:
            data: Registration data
            
        Returns:
            Validated data
            
        Raises:
            ValidationError: If validation fails
        """
        try:
            # Validate passwords match
            if data.get('password') != data.get('confirm_password'):
                raise ValidationError('Passwords do not match')
            
            validated_data = self.schemas['user_registration'].load(data)
            return validated_data
            
        except ValidationError as e:
            raise ValidationError(f'Validation failed: {e.messages}')
    
    def validate_user_login(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate user login data
        
        Args:
            data: Login data
            
        Returns:
            Validated data
            
        Raises:
            ValidationError: If validation fails
        """
        try:
            validated_data = self.schemas['user_login'].load(data)
            return validated_data
            
        except ValidationError as e:
            raise ValidationError(f'Validation failed: {e.messages}')
    
    def validate_position(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate position data
        
        Args:
            data: Position data
            
        Returns:
            Validated data
            
        Raises:
            ValidationError: If validation fails
        """
        try:
            validated_data = self.schemas['position'].load(data)
            
            # Additional validation for salary range
            if 'salary_min' in validated_data and 'salary_max' in validated_data:
                if validated_data['salary_min'] > validated_data['salary_max']:
                    raise ValidationError('Minimum salary cannot be greater than maximum salary')
            
            return validated_data
            
        except ValidationError as e:
            raise ValidationError(f'Validation failed: {e.messages}')
    
    def sanitize_input(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize input data to prevent XSS and injection attacks
        
        Args:
            data: Input data
            
        Returns:
            Sanitized data
        """
        import html
        import re
        
        sanitized = {}
        
        for key, value in data.items():
            if isinstance(value, str):
                # Remove potentially dangerous characters
                sanitized_value = html.escape(value.strip())
                # Remove script tags and other dangerous patterns
                sanitized_value = re.sub(r'<script.*?</script>', '', sanitized_value, flags=re.IGNORECASE)
                sanitized_value = re.sub(r'javascript:', '', sanitized_value, flags=re.IGNORECASE)
                sanitized_value = re.sub(r'on\w+\s*=', '', sanitized_value, flags=re.IGNORECASE)
                sanitized[key] = sanitized_value
            else:
                sanitized[key] = value
        
        return sanitized 