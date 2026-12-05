"""
This module provides a class for interacting with the Tags
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.tag import (
    Tag,
    TagCreate,
    TagUpdate
)
from ..models.api_wrapper import APIListResponse


class TagsResource(BaseResource):
    """
    A class to interact with the Tags endpoint.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Tag]:
        """
        Retrieves a paginated list of all tags.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Tag objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "tags",
            params=params or None,
            response_model=Tag,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Tag]:
        """
        Asynchronously retrieves a paginated list of all tags.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Tag objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "tags",
            params=params or None,
            response_model=Tag,
            is_list_response=True
        )

    def create(self, payload: TagCreate) -> Tag:
        """
        Creates a new tag.

        Args:
            payload: A TagCreate object with the tag's details.

        Returns:
            The created Tag object.
        """
        return self._request(
            "POST",
            "tags",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Tag
        )

    async def acreate(self, payload: TagCreate) -> Tag:
        """
        Asynchronously creates a new tag.

        Args:
            payload: A TagCreate object with the tag's details.

        Returns:
            The created Tag object.
        """
        return await self._arequest(
            "POST",
            "tags",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Tag
        )

    def update(self, uid: str, payload: TagUpdate) -> Tag:
        """
        Updates an existing tag.

        Args:
            uid: The unique identifier of the tag to update.
            payload: A TagUpdate object with the details to update.

        Returns:
            The updated Tag object.
        """
        return self._request(
            "PUT",
            f"tags/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Tag
        )

    async def aupdate(self, uid: str, payload: TagUpdate) -> Tag:
        """
        Asynchronously updates an existing tag.

        Args:
            uid: The unique identifier of the tag to update.
            payload: A TagUpdate object with the details to update.

        Returns:
            The updated Tag object.
        """
        return await self._arequest(
            "PUT",
            f"tags/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Tag
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific tag by its UID.

        Args:
            uid: The unique identifier of the tag to delete.
        """
        self._request(
            "DELETE",
            f"tags/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific tag by its UID.

        Args:
            uid: The unique identifier of the tag to delete.
        """
        await self._arequest(
            "DELETE",
            f"tags/{uid}"
        )