"""
Position model using OOP principles
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from models.base_model import BaseModel, ModelManager
from pymongo.collection import Collection
from bson import ObjectId


class Position(BaseModel):
    """
    Position model class
    """
    
    def __init__(self, **kwargs):
        """
        Initialize position model
        
        Args:
            **kwargs: Position data
        """
        self._id: str = ""
        self.name_position: str = ""
        self.describe_position: str = ""
        self.account: str = ""
        self.analyze_positions: List[str] = []
        super().__init__(**kwargs)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert position to dictionary"""
        data = {
            '_id': self._id,
            'name_position': self.name_position,
            'describe_position': self.describe_position,
            'account': self.account,
            'analyze_positions': self.analyze_positions,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
        
        return data
    
    def from_dict(self, data: Dict[str, Any]) -> 'Position':
        """Create position from dictionary"""
        position = Position()
        
        position._id = data.get('_id', '')
        position.name_position = data.get('name_position', '')
        position.describe_position = data.get('describe_position', '')
        position.account = data.get('account', '')
        position.analyze_positions = data.get('analyze_positions', [])
        position.created_at = data.get('created_at')
        position.updated_at = data.get('updated_at')
        
        return position
    
    def validate(self) -> bool:
        """Validate position data"""
        if not self._id:
            return False
        
        if not self.name_position or len(self.name_position) < 2:
            return False
        
        if not self.describe_position or len(self.describe_position) < 10:
            return False
        
        if not self.account or len(self.account) < 2:
            return False
        
        if not isinstance(self.analyze_positions, list):
            return False
        
        return True
    
    def add_analyze_position(self, position: str) -> None:
        """Add analyze position"""
        if position not in self.analyze_positions:
            self.analyze_positions.append(position)
    
    def remove_analyze_position(self, position: str) -> None:
        """Remove analyze position"""
        if position in self.analyze_positions:
            self.analyze_positions.remove(position)
    
    def get_public_data(self) -> Dict[str, Any]:
        """Get public position data"""
        return {
            'id': self._id,
            'name_position': self.name_position,
            'describe_position': self.describe_position,
            'account': self.account,
            'analyze_positions': self.analyze_positions,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }


class PositionManager(ModelManager):
    """
    Position manager class
    """
    
    def __init__(self):
        """Initialize position manager"""
        super().__init__('positions')
    
    def _get_model_class(self) -> type:
        """Get Position model class"""
        return Position
    
    def get_by_name(self, name: str) -> Optional[Position]:
        """Get position by name"""
        return self.get_by_field('name_position', name)
    
    def get_by_account(self, account: str) -> List[Position]:
        """Get positions by account"""
        return self.get_by_field_list('account', account)
    
    def search_by_name(self, name: str) -> List[Position]:
        """Search positions by name (partial match)"""
        if not self._check_collection():
            return []
        
        try:
            import re
            regex = re.compile(name, re.IGNORECASE)
            cursor = self.collection.find({'name_position': regex})
            positions = []
            
            for data in cursor:
                positions.append(Position().from_dict(data))
            
            return positions
        except Exception as e:
            print(f"Error searching positions by name: {e}")
            return []
    
    def get_positions_by_analyze(self, analyze_position: str) -> List[Position]:
        """Get positions by analyze position"""
        if not self._check_collection():
            return []
        
        try:
            cursor = self.collection.find({'analyze_positions': analyze_position})
            positions = []
            
            for data in cursor:
                positions.append(Position().from_dict(data))
            
            return positions
        except Exception as e:
            print(f"Error getting positions by analyze: {e}")
            return []
    
    def update_analyze_positions(self, id_value: str, analyze_positions: List[str]) -> bool:
        """Update analyze positions"""
        if not self._check_collection():
            return False
        
        try:
            from bson import ObjectId
            result = self.collection.update_one(
                {'_id': ObjectId(id_value)},
                {'$set': {
                    'analyze_positions': analyze_positions,
                    'updated_at': datetime.utcnow()
                }}
            )
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating analyze positions: {e}")
            return False
    
    def count(self, filters: Dict[str, Any] = None) -> int:
        """Count positions"""
        if not self.collection:
            return 0
        
        query = filters or {}
        return self.collection.count_documents(query) 