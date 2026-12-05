"""
This module provides a class for interacting with the Reviews endpoint of the
Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.review import Review, ReviewCreate, ReviewListResponse, ReviewSingleResponse
from ..models.api_wrapper import APIListResponse


class ReviewsResource(BaseResource):
    """
    A class to interact with the Reviews endpoint of the Hostfully API.
    """

    def _prepare_list_params(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None,
        source: Optional[str] = "HOSTFULLY",
    ) -> dict:
        """Builds the dictionary of query parameters for list methods."""
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if agency_uid:
            params["agencyUid"] = agency_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after
        if updatedsince:
            params["updatedSince"] = updatedsince
        if source:
            params["source"] = source
        return params

    def list_all(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None,
        source: Optional[str] = "HOSTFULLY",
    ) -> APIListResponse[Review]:
        """
        Returns a single list of all reviews from all pages.
        
        Args:
            property_uid (Optional): The unique identifier of the property.
            agency_uid (Optional): The unique identifier of the agency.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.
            updatedsince (Optional): Filter reviews updated since this date.
            source (Optional): Filter by review source (e.g., BOOKING_DOT_COM, VRBO, AIRBNB). 
                              Defaults to HOSTFULLY.
        
        Returns:
            APIListResponse[Review]: A list response containing all reviews.
        """
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince, source=source
        )
        return super()._list_all(
            "GET", "reviews", response_model=Review, params=params
        )

    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None,
        source: Optional[str] = "HOSTFULLY"
    ) -> ReviewListResponse:
        """
        Retrieves a paginated list of all reviews for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.
            updatedsince (Optional): Filter reviews updated since this date.
            source (Optional): Filter by review source (e.g., BOOKING_DOT_COM, VRBO, AIRBNB, 
                              FACEBOOK, TRIPADVISOR, REVYOOS, HOSTFULLY). Defaults to HOSTFULLY.

        Returns:
            A ReviewListResponse object containing a list of Review objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after
        if updatedsince:
            params["updatedsince"] = updatedsince
        if source:
            params["source"] = source

        return self._request(
            "GET",
            "reviews",
            params=params,
            response_model=ReviewListResponse
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None,
        source: Optional[str] = "HOSTFULLY"
    ) -> ReviewListResponse:
        """
        Asynchronously retrieves a paginated list of all reviews for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.
            updatedsince (Optional): Filter reviews updated since this date.
            source (Optional): Filter by review source (e.g., BOOKING_DOT_COM, VRBO, AIRBNB, 
                              FACEBOOK, TRIPADVISOR, REVYOOS, HOSTFULLY). Defaults to HOSTFULLY.

        Returns:
            A ReviewListResponse object containing a list of Review objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after
        if updatedsince:
            params["updatedsince"] = updatedsince
        if source:
            params["source"] = source

        return await self._arequest(
            "GET",
            "reviews",
            params=params,
            response_model=ReviewListResponse
        )

    def get(self, review_uid: str) -> ReviewSingleResponse:
        """
        Retrieves a single review by its UID.

        Args:
            review_uid: The unique identifier of the review.

        Returns:
            A ReviewSingleResponse object containing the review.
        """
        return self._request(
            "GET",
            f"reviews/{review_uid}",
            response_model=ReviewSingleResponse
        )

    def create(self, payload: ReviewCreate) -> Review:
        """
        Creates a new review for a property.

        Args:
            payload: A ReviewCreate object with the review's details.

        Returns:
            The created Review object.
        """
        return self._request(
            "POST",
            "reviews",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Review
        )

    async def acreate(self, payload: ReviewCreate) -> Review:
        """
        Asynchronously creates a new review for a property.

        Args:
            payload: A ReviewCreate object with the review's details.

        Returns:
            The created Review object.
        """
        return await self._arequest(
            "POST",
            "reviews",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Review
        )
    
    def update(self, uid: str, payload: ReviewCreate) -> Review:
        """
        Updates an existing review.

        Args:
            uid: The unique identifier of the review to update.
            payload: A ReviewCreate object with the updated review details.

        Returns:
            The updated Review object.
        """
        endpoint = f"reviews/{uid}"
        return self._request(
            "PUT",
            endpoint,
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Review
        )
    
    def delete(self, uid: str) -> None:
        """
        Deletes a review.

        Args:
            uid: The unique identifier of the review to delete.

        Returns:
            None
        """
        endpoint = f"reviews/{uid}"
        self._request("DELETE", endpoint)