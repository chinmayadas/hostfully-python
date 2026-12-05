"""
This module provides a class for interacting with the Photos endpoint of the
Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.photo import Photo, PhotoCreate, PhotoUpdate
from ..models.api_wrapper import APIListResponse


class PhotosResource(BaseResource):
    """
    A class to interact with the Photos endpoint of the Hostfully API.
    """

    def _prepare_list_params(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None,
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
        return params

    def list_all(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None,
    ) -> APIListResponse[Photo]:
        """Returns a single list of all leads from all pages."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._list_all(
            "GET", "photos", response_model=Photo, params=params
        )

    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Photo]:
        """
        Retrieves a paginated list of all photos for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Photo objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "photos",
            params=params,
            response_model=Photo,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Photo]:
        """
        Asynchronously retrieves a paginated list of photos for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Photo objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "photos",
            params=params,
            response_model=Photo,
            is_list_response=True
        )

    def create(self, payload: PhotoCreate) -> Photo:
        """
        Creates a new photo for a property.

        Args:
            payload: A PhotoCreate object with the photo's details.

        Returns:
            The created Photo object.
        """
        return self._request(
            "POST",
            "photos",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Photo
        )

    async def acreate(self, payload: PhotoCreate) -> Photo:
        """
        Asynchronously creates a new photo for a property.

        Args:
            payload: A PhotoCreate object with the photo's details.

        Returns:
            The created Photo object.
        """
        return await self._arequest(
            "POST",
            "photos",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Photo
        )

    def update(self, uid: str, payload: PhotoUpdate) -> Photo:
        """
        Updates an existing photo.

        Args:
            uid: The unique identifier of the photo to update.
            payload: A PhotoUpdate object with the details to update.

        Returns:
            The updated Photo object.
        """
        return self._request(
            "PUT",
            f"photos/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Photo
        )

    async def aupdate(self, uid: str, payload: PhotoUpdate) -> Photo:
        """
        Asynchronously updates an existing photo.

        Args:
            uid: The unique identifier of the photo to update.
            payload: A PhotoUpdate object with the details to update.

        Returns:
            The updated Photo object.
        """
        return await self._arequest(
            "PUT",
            f"photos/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Photo
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific photo by its UID.

        Args:
            uid: The unique identifier of the photo to delete.
        """
        self._request(
            "DELETE",
            f"photos/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific photo by its UID.

        Args:
            uid: The unique identifier of the photo to delete.
        """
        await self._arequest(
            "DELETE",
            f"photos/{uid}"
        )