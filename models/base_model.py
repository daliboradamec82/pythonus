"""
Base model using OOP principles
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime
from bson import ObjectId


class BaseModel(ABC):
    """
    Abstract base model class
    """
    
    def __init__(self, **kwargs):
        """
        Initialize model with data
        
        Args:
            **kwargs: Model data
        """
        self._id: Optional[str] = None
        self.created_at: Optional[datetime] = None
        self.updated_at: Optional[datetime] = None
        
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert model to dictionary
        
        Returns:
            Model as dictionary
        """
        pass
    
    @abstractmethod
    def from_dict(self, data: Dict[str, Any]) -> 'BaseModel':
        """
        Create model from dictionary
        
        Args:
            data: Model data
            
        Returns:
            Model instance
        """
        pass
    
    @abstractmethod
    def validate(self) -> bool:
        """
        Validate model data
        
        Returns:
            True if valid
        """
        pass
    
    def get_id(self) -> Optional[str]:
        """Get model ID"""
        return self._id
    
    def set_id(self, id_value: str) -> None:
        """Set model ID"""
        self._id = id_value
    
    def update_timestamps(self) -> None:
        """Update timestamps"""
        now = datetime.utcnow()
        if not self.created_at:
            self.created_at = now
        self.updated_at = now


class ModelManager:
    """
    Abstract base class for model managers with generic CRUD operations
    """
    
    def __init__(self, collection_name: str):
        """
        Initialize model manager
        
        Args:
            collection_name: Database collection name
        """
        self.collection_name = collection_name
        self.collection = None
    
    def _check_collection(self) -> bool:
        """
        Check if collection is available
        
        Returns:
            True if collection is available
        """
        return self.collection is not None
    
    def _get_model_class(self) -> type:
        """
        Get the model class for this manager
        
        Returns:
            Model class
        """
        raise NotImplementedError("Subclasses must implement _get_model_class")
    
    def create(self, model: BaseModel) -> BaseModel:
        """
        Create model in database (generic implementation)
        
        Args:
            model: Model to create
            
        Returns:
            Created model
        """
        if not model.validate():
            raise ValueError("Invalid model data")
        
        model.update_timestamps()
        data = model.to_dict()
        
        if self._check_collection():
            try:
                result = self.collection.insert_one(data)
                model.set_id(str(result.inserted_id))
            except Exception as e:
                print(f"Error creating {self.collection_name}: {e}")
        
        return model
    
    def get_by_id(self, id_value: str) -> Optional[BaseModel]:
        """
        Get model by ID (generic implementation)
        
        Args:
            id_value: Model ID
            
        Returns:
            Model if found
        """
        if not self._check_collection():
            return None
        
        try:
            from bson import ObjectId
            data = self.collection.find_one({'_id': ObjectId(id_value)})
            if data:
                return self._get_model_class()().from_dict(data)
        except Exception as e:
            print(f"Error getting {self.collection_name} by ID: {e}")
        
        return None
    
    def get_by_field(self, field: str, value: Any) -> Optional[BaseModel]:
        """
        Get model by field value (generic implementation)
        
        Args:
            field: Field name
            value: Field value
            
        Returns:
            Model if found
        """
        if not self._check_collection():
            return None
        
        try:
            data = self.collection.find_one({field: value})
            if data:
                return self._get_model_class()().from_dict(data)
        except Exception as e:
            print(f"Error getting {self.collection_name} by {field}: {e}")
        
        return None
    
    def get_by_field_list(self, field: str, value: Any) -> List[BaseModel]:
        """
        Get models by field value (generic implementation)
        
        Args:
            field: Field name
            value: Field value
            
        Returns:
            List of models
        """
        if not self._check_collection():
            return []
        
        try:
            cursor = self.collection.find({field: value})
            models = []
            
            for data in cursor:
                models.append(self._get_model_class()().from_dict(data))
            
            return models
        except Exception as e:
            print(f"Error getting {self.collection_name} list by {field}: {e}")
            return []
    
    def update(self, id_value: str, model: BaseModel) -> Optional[BaseModel]:
        """
        Update model (generic implementation)
        
        Args:
            id_value: Model ID
            model: Updated model data
            
        Returns:
            Updated model
        """
        if not self._check_collection():
            return None
        
        model.update_timestamps()
        data = model.to_dict()
        
        try:
            from bson import ObjectId
            result = self.collection.update_one(
                {'_id': ObjectId(id_value)},
                {'$set': data}
            )
            
            if result.modified_count > 0:
                return self.get_by_id(id_value)
        except Exception as e:
            print(f"Error updating {self.collection_name}: {e}")
        
        return None
    
    def delete(self, id_value: str) -> bool:
        """
        Delete model (generic implementation)
        
        Args:
            id_value: Model ID
            
        Returns:
            True if deleted
        """
        if not self._check_collection():
            return False
        
        try:
            from bson import ObjectId
            result = self.collection.delete_one({'_id': ObjectId(id_value)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error deleting {self.collection_name}: {e}")
            return False
    
    def list(self, filters: Dict[str, Any] = None, limit: int = 100, skip: int = 0) -> List[BaseModel]:
        """
        List models (generic implementation)
        
        Args:
            filters: Query filters
            limit: Result limit
            skip: Result skip
            
        Returns:
            List of models
        """
        if not self._check_collection():
            return []
        
        try:
            query = filters or {}
            cursor = self.collection.find(query).skip(skip).limit(limit)
            models = []
            
            for data in cursor:
                models.append(self._get_model_class()().from_dict(data))
            
            return models
        except Exception as e:
            print(f"Error listing {self.collection_name}: {e}")
            return []
    
    def count(self, filters: Dict[str, Any] = None) -> int:
        """
        Count models (generic implementation)
        
        Args:
            filters: Query filters
            
        Returns:
            Number of models
        """
        if not self._check_collection():
            return 0
        
        try:
            query = filters or {}
            return self.collection.count_documents(query)
        except Exception as e:
            print(f"Error counting {self.collection_name}: {e}")
            return 0
    
    def set_collection(self, collection) -> None:
        """Set database collection"""
        self.collection = collection 