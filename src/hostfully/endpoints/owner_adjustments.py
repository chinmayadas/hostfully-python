"""
This module provides a class for interacting with the Owner Adjustments
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.owner_adjustment import (
    OwnerAdjustment,
    OwnerAdjustmentCreate,
    OwnerAdjustmentUpdate
)
from ..models.api_wrapper import APIListResponse


class OwnerAdjustmentsResource(BaseResource):
    """
    A class to interact with the Owner Adjustments endpoint.
    """
    def list(
        self,
        owner_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[OwnerAdjustment]:
        """
        Retrieves a paginated list of all adjustments for a specific owner.

        Args:
            owner_uid: The unique identifier of the owner.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of OwnerAdjustment
            objects and pagination metadata.
        """
        params = {"ownerUid": owner_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "owneradjustments",
            params=params,
            response_model=OwnerAdjustment,
            is_list_response=True
        )

    async def alist(
        self,
        owner_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[OwnerAdjustment]:
        """
        Asynchronously retrieves a paginated list of adjustments for an owner.

        Args:
            owner_uid: The unique identifier of the owner.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of OwnerAdjustment
            objects and pagination metadata.
        """
        params = {"ownerUid": owner_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "owneradjustments",
            params=params,
            response_model=OwnerAdjustment,
            is_list_response=True
        )

    def get(self, uid: str) -> OwnerAdjustment:
        """
        Retrieves a single owner adjustment by its UID.

        Args:
            uid: The unique identifier of the owner adjustment.

        Returns:
            An OwnerAdjustment object.
        """
        return self._request(
            "GET",
            f"owneradjustments/{uid}",
            response_model=OwnerAdjustment
        )

    async def aget(self, uid: str) -> OwnerAdjustment:
        """
        Asynchronously retrieves a single owner adjustment by its UID.

        Args:
            uid: The unique identifier of the owner adjustment.

        Returns:
            An OwnerAdjustment object.
        """
        return await self._arequest(
            "GET",
            f"owneradjustments/{uid}",
            response_model=OwnerAdjustment
        )

    def create(self, payload: OwnerAdjustmentCreate) -> OwnerAdjustment:
        """
        Creates a new owner adjustment.

        Args:
            payload: An OwnerAdjustmentCreate object with the adjustment details.

        Returns:
            The created OwnerAdjustment object.
        """
        return self._request(
            "POST",
            "owneradjustments",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=OwnerAdjustment
        )

    async def acreate(self, payload: OwnerAdjustmentCreate) -> OwnerAdjustment:
        """
        Asynchronously creates a new owner adjustment.

        Args:
            payload: An OwnerAdjustmentCreate object with the adjustment details.

        Returns:
            The created OwnerAdjustment object.
        """
        return await self._arequest(
            "POST",
            "owneradjustments",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=OwnerAdjustment
        )

    def update(self, uid: str, payload: OwnerAdjustmentUpdate) -> OwnerAdjustment:
        """
        Updates an existing owner adjustment.

        Args:
            uid: The unique identifier of the owner adjustment to update.
            payload: An OwnerAdjustmentUpdate object with the details to update.

        Returns:
            The updated OwnerAdjustment object.
        """
        return self._request(
            "PUT",
            f"owneradjustments/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=OwnerAdjustment
        )

    async def aupdate(self, uid: str, payload: OwnerAdjustmentUpdate) -> OwnerAdjustment:
        """
        Asynchronously updates an existing owner adjustment.

        Args:
            uid: The unique identifier of the owner adjustment to update.
            payload: An OwnerAdjustmentUpdate object with the details to update.

        Returns:
            The updated OwnerAdjustment object.
        """
        return await self._arequest(
            "PUT",
            f"owneradjustments/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=OwnerAdjustment
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific owner adjustment by its UID.

        Args:
            uid: The unique identifier of the owner adjustment to delete.
        """
        self._request(
            "DELETE",
            f"owneradjustments/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific owner adjustment by its UID.

        Args:
            uid: The unique identifier of the owner adjustment to delete.
        """
        await self._arequest(
            "DELETE",
            f"owneradjustments/{uid}"
        )