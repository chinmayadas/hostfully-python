"""
Pydantic models for the Review resource.
"""
from datetime import date, datetime
from typing import Optional, Dict, Any, List
from pydantic import Field
from .base import HostfullyBaseModel


class ReviewBase(HostfullyBaseModel):
    """
    Base model for a Review.
    """
    property_uid: str
    booking_uid: str
    rating: int
    comment: str
    is_public: bool = True
    reviewer_name: Optional[str] = None
    review_date: Optional[date] = None


class ReviewCreate(ReviewBase):
    """
    The payload for creating a new Review.
    """
    pass

class ReviewUpdate(ReviewBase):
    """
    The payload for updating an existing Review.
    """
    pass


class RatingCategory(HostfullyBaseModel):
    """
    Represents a single rating category within a review.
    """
    category: Optional[str] = None
    rate: Optional[int] = None
    comment: Optional[str] = None


class ReviewResponseDetails(HostfullyBaseModel):
    """
    Represents the response to a review (reply from host).
    """
    content: Optional[str] = None
    responseDateTimeUTC: Optional[str] = None


class Review(HostfullyBaseModel):
    """
    Represents a Review object returned by the API.
    Matches the actual Hostfully API response structure.
    
    Note: Some fields are Optional to handle cases where API returns null/missing values.
    API sometimes returns "Unknown" for author when actual author is not available.
    """
    uid: str
    author: Optional[str] = "Unknown"  # Can be "Unknown" or missing
    title: Optional[str] = None
    content: Optional[str] = ""  # Can be empty or missing
    rating: int  # Required - always present
    date: Optional[str] = None  # Date as string in YYYY-MM-DD format
    propertyUid: str  # Required - always present
    leadUid: Optional[str] = None
    source: Optional[str] = None
    privateFeedback: Optional[str] = None
    reviewResponse: Optional[ReviewResponseDetails] = None  # Host's reply (dict object)
    ratingCategories: Optional[List[RatingCategory]] = None  # List of rating categories
    updatedUtcDateTime: Optional[str] = None  # ISO datetime string, can be missing


class ReviewListResponse(HostfullyBaseModel):
    """
    Response model for the reviews list API endpoint.
    """
    reviews: List[Review]
    metadata: Dict[str, Any] = Field(alias="_metadata")
    paging: Dict[str, Any] = Field(alias="_paging")


class ReviewSingleResponse(HostfullyBaseModel):
    """
    Response model for the single review API endpoint.
    """
    review: Review