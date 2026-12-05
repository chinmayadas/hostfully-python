"""
Pydantic model for a standard API list response wrapper.
"""
from typing import Generic, List, TypeVar

from pydantic import RootModel

from .base import HostfullyBaseModel
from .pagination_metadata import PaginationMetadata

# Create a generic TypeVar to represent the type of data in the list
T = TypeVar("T")


# --- NEW: The "Smart List" Model ---
class ModelList(RootModel[List[T]], Generic[T]):
    """
    A Pydantic RootModel that wraps a list of models, allowing us to add
    custom methods like model_dump() for easy serialization of the entire list.
    """
    def __iter__(self):
        return iter(self.root)

    def __getitem__(self, item):
        return self.root[item]

    def __len__(self) -> int:
        return len(self.root)

    def __bool__(self) -> bool:
        return bool(self.root)

    def model_dump(self, **kwargs) -> List[dict]:
        """
        Serializes the entire list of models into a list of dictionaries.
        This provides the consistent .model_dump() interface you wanted.
        """
        # Use a list comprehension to call model_dump() on each item.
        return [item.model_dump(**kwargs) for item in self.root]



class APIListResponse(HostfullyBaseModel, Generic[T]):
    """
    A generic wrapper for API responses that return a list of items.
    The 'data' field is now our custom ModelList for consistent serialization.
    """
    data: ModelList[T]
    pagination: PaginationMetadata