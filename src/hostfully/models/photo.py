"""
Pydantic models for the Photo resource.
"""
from typing import Optional
from .base import HostfullyBaseModel


class PhotoBase(HostfullyBaseModel):
    """
    Base model for a Photo.
    """
    propertyUid: str
    originalImageUrl: str
    description: Optional[str] = None
    displayOrder: Optional[int] = None


class PhotoCreate(PhotoBase):
    """
    The payload for creating a new Photo.
    """
    pass


class PhotoUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Photo.
    """
    description: Optional[str] = None
    displayOrder: Optional[int] = None


class Photo(PhotoBase):
    """
    Represents a Photo object returned by the API.
    """
    uid: str
    largeScaleImageUrl: Optional[str] = None
    mediumScaleImageUrl: Optional[str] = None
    largeThumbnailScaleImageUrl: Optional[str] = None
    mediumThumbnailScaleImageUrl: Optional[str] = None
    airbnbRoomId: Optional[str] = None
    pmpRoomUid: Optional[str] = None
    hotelUid: Optional[str] = None