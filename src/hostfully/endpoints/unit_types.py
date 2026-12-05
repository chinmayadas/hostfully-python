"""
This module provides a class for interacting with the Unit Types
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.unit_type import (
    UnitType,
    UnitTypeCreate,
    UnitTypeUpdate
)
from ..models.api_wrapper import APIListResponse


class UnitTypesResource(BaseResource):
    """
    A class to interact with the Unit Types endpoint.
    """
    def list(
        self,
        multi_unit_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[UnitType]:
        """
        Retrieves a paginated list of all unit types for a specific multi-unit.

        Args:
            multi_unit_uid: The unique identifier of the multi-unit.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of UnitType objects
            and pagination metadata.
        """
        params = {"multiUnitUid": multi_unit_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "unittypes",
            params=params,
            response_model=UnitType,
            is_list_response=True
        )

    async def alist(
        self,
        multi_unit_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[UnitType]:
        """
        Asynchronously retrieves a paginated list of all unit types.

        Args:
            multi_unit_uid: The unique identifier of the multi-unit.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of UnitType objects
            and pagination metadata.
        """
        params = {"multiUnitUid": multi_unit_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "unittypes",
            params=params,
            response_model=UnitType,
            is_list_response=True
        )

    def get(self, uid: str) -> UnitType:
        """
        Retrieves a single unit type by its UID.

        Args:
            uid: The unique identifier of the unit type.

        Returns:
            A UnitType object.
        """
        return self._request(
            "GET",
            f"unittypes/{uid}",
            response_model=UnitType
        )

    async def aget(self, uid: str) -> UnitType:
        """
        Asynchronously retrieves a single unit type by its UID.

        Args:
            uid: The unique identifier of the unit type.

        Returns:
            A UnitType object.
        """
        return await self._arequest(
            "GET",
            f"unittypes/{uid}",
            response_model=UnitType
        )

    def create(self, payload: UnitTypeCreate) -> UnitType:
        """
        Creates a new unit type.

        Args:
            payload: A UnitTypeCreate object with the unit type's details.

        Returns:
            The created UnitType object.
        """
        return self._request(
            "POST",
            "unittypes",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=UnitType
        )

    async def acreate(self, payload: UnitTypeCreate) -> UnitType:
        """
        Asynchronously creates a new unit type.

        Args:
            payload: A UnitTypeCreate object with the unit type's details.

        Returns:
            The created UnitType object.
        """
        return await self._arequest(
            "POST",
            "unittypes",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=UnitType
        )

    def update(self, uid: str, payload: UnitTypeUpdate) -> UnitType:
        """
        Updates an existing unit type.

        Args:
            uid: The unique identifier of the unit type to update.
            payload: A UnitTypeUpdate object with the details to update.

        Returns:
            The updated UnitType object.
        """
        return self._request(
            "PUT",
            f"unittypes/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=UnitType
        )

    async def aupdate(self, uid: str, payload: UnitTypeUpdate) -> UnitType:
        """
        Asynchronously updates an existing unit type.

        Args:
            uid: The unique identifier of the unit type to update.
            payload: A UnitTypeUpdate object with the details to update.

        Returns:
            The updated UnitType object.
        """
        return await self._arequest(
            "PUT",
            f"unittypes/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=UnitType
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific unit type by its UID.

        Args:
            uid: The unique identifier of the unit type to delete.
        """
        self._request(
            "DELETE",
            f"unittypes/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific unit type by its UID.

        Args:
            uid: The unique identifier of the unit type to delete.
        """
        await self._arequest(
            "DELETE",
            f"unittypes/{uid}"
        )