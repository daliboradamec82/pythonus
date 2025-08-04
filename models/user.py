"""
User model using OOP principles
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from models.base_model import BaseModel, ModelManager
from pymongo.collection import Collection
from bson import ObjectId


class User(BaseModel):
    """
    User model class
    """
    
    def __init__(self, **kwargs):
        """
        Initialize user model
        
        Args:
            **kwargs: User data
        """
        self.username: str = ""
        self.email: str = ""
        self.password: str = ""
        self.role: str = "user"
        super().__init__(**kwargs)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert user to dictionary"""
        data = {
            'username': self.username,
            'email': self.email,
            'password': self.password,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if self._id:
            data['_id'] = self._id
            
        return data
    
    def from_dict(self, data: Dict[str, Any]) -> 'User':
        """Create user from dictionary"""
        user = User()
        
        if '_id' in data:
            user._id = str(data['_id'])
        
        user.username = data.get('username', '')
        user.email = data.get('email', '')
        user.password = data.get('password', '')
        user.role = data.get('role', 'user')
        
        # Parse datetime strings
        if data.get('created_at'):
            if isinstance(data['created_at'], str):
                user.created_at = datetime.fromisoformat(data['created_at'].replace('Z', '+00:00'))
            else:
                user.created_at = data['created_at']
                
        if data.get('updated_at'):
            if isinstance(data['updated_at'], str):
                user.updated_at = datetime.fromisoformat(data['updated_at'].replace('Z', '+00:00'))
            else:
                user.updated_at = data['updated_at']
        
        return user
    
    def validate(self) -> bool:
        """Validate user data"""
        if not self.username or len(self.username) < 3:
            return False
        
        if not self.email or '@' not in self.email:
            return False
        
        if not self.password or len(self.password) < 6:
            return False
        
        if self.role not in ['user', 'admin', 'superAdmin']:
            return False
        
        return True
    
    def get_public_data(self) -> Dict[str, Any]:
        """Get public user data (without password)"""
        return {
            'id': self._id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'updatedAt': self.updated_at.isoformat() if self.updated_at else None
        }


class UserManager(ModelManager):
    """
    User manager class
    """
    
    def __init__(self):
        """Initialize user manager"""
        super().__init__('users')
    
    def _get_model_class(self) -> type:
        """Get User model class"""
        return User
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return self.get_by_field('email', email)
    
    def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        return self.get_by_field('username', username)
    
    def update_role(self, id_value: str, new_role: str) -> bool:
        """Update user role"""
        if not self._check_collection():
            return False
        
        try:
            from bson import ObjectId
            result = self.collection.update_one(
                {'_id': ObjectId(id_value)},
                {'$set': {'role': new_role, 'updated_at': datetime.utcnow()}}
            )
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating user role: {e}")
            return False
    
    def count(self, filters: Dict[str, Any] = None) -> int:
        """Count users"""
        if self.collection is None:
            return 0
        
        try:
            return self.collection.count_documents(filters or {})
        except:
            return 0 