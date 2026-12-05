"""
Pydantic models for the Room resource.
"""
from typing import Literal, Optional, Dict, List
from pydantic import Field
from .base import HostfullyBaseModel

# Define the possible types for a room (extended with ART_STUDIO)
RoomType = Literal[
    "BEDROOM",
    "LIVING_ROOM", 
    "KITCHEN",
    "BATHROOM",
    "DINING_ROOM",
    "OTHER",
    "ART_STUDIO",
    "FULL_BATHROOM",
    "EXTERIOR",
    "KITCHENETTE",
    "POOL",
    "BALCONY",
    "LAUNDRY_ROOM",
    "ROOFTOP",
    "GARDEN",
    "HOT_TUB",
    "HALF_BATHROOM",
    "TERRACE",
    "BACKYARD",
    "COURTYARD",
    "STUDIO"

]



# Define the possible bed types based on API response keys
BedType = Literal[
    "singleBed",
    "queenBed", 
    "kingBed",
    "doubleBed",
    "sofaBed",
    "hammockBed",
    "waterBed",
    "airMattress",
    "toddlerBed",
    "futonBed",
    "floorMattress",
    "couch",
    "bunkBed",
    "crib"
]


class RoomBase(HostfullyBaseModel):
    """
    Base model for a Room based on actual API response.
    """
    uid: str
    roomNumber: int
    roomType: RoomType
    hasPrivateBathroom: bool
    bedCounts: Optional[Dict[BedType, int]] = Field(default_factory=dict)


class RoomCreate(HostfullyBaseModel):
    """
    The payload for creating a new Room - adjust based on API requirements.
    """
    propertyUid: str
    name: str
    type: RoomType
    beds: Optional[List[Dict[str, int]]] = Field(default_factory=list)


class RoomUpdate(HostfullyBaseModel):
    """
    The payload for updating an existing Room.
    """
    name: Optional[str] = None
    type: Optional[RoomType] = None
    beds: Optional[List[Dict[str, int]]] = None


class Room(RoomBase):
    """
    Represents a Room object returned by the API - matches the response structure.
    """
    pass


class Metadata(HostfullyBaseModel):
    """
    Metadata for list responses.
    """
    count: int
    totalCount: int


class RoomListResponse(HostfullyBaseModel):
    """
    Response model for listing rooms.
    """
    rooms: List[Room]
    _metadata: Metadata