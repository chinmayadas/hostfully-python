"""
Pydantic model for pagination metadata returned by the Hostfully API.
"""
from typing import Optional
from .base import HostfullyBaseModel


class PaginationMetadata(HostfullyBaseModel):
    """
    Represents the pagination information included in list API responses.
    """
    has_next_page: bool
    end_cursor: Optional[str] = None