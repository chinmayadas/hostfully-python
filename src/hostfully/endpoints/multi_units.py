"""
This module provides a class for interacting with the Multi-Units endpoint of
the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.multi_unit import MultiUnit, MultiUnitCreate, MultiUnitUpdate
from ..models.api_wrapper import APIListResponse


class MultiUnitsResource(BaseResource):
    """
    A class to interact with the Multi-Units endpoint of the Hostfully API.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[MultiUnit]:
        """
        Retrieves a paginated list of all multi-units.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of MultiUnit objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "multiunits",
            params=params or None,
            response_model=MultiUnit,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[MultiUnit]:
        """
        Asynchronously retrieves a paginated list of all multi-units.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of MultiUnit objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "multiunits",
            params=params or None,
            response_model=MultiUnit,
            is_list_response=True
        )

    def get(self, uid: str) -> MultiUnit:
        """
        Retrieves a single multi-unit by its UID.

        Args:
            uid: The unique identifier of the multi-unit.

        Returns:
            A MultiUnit object.
        """
        return self._request(
            "GET",
            f"multiunits/{uid}",
            response_model=MultiUnit
        )

    async def aget(self, uid: str) -> MultiUnit:
        """
        Asynchronously retrieves a single multi-unit by its UID.

        Args:
            uid: The unique identifier of the multi-unit.

        Returns:
            A MultiUnit object.
        """
        return await self._arequest(
            "GET",
            f"multiunits/{uid}",
            response_model=MultiUnit
        )

    def create(self, payload: MultiUnitCreate) -> MultiUnit:
        """
        Creates a new multi-unit.

        Args:
            payload: A MultiUnitCreate object with the multi-unit's details.

        Returns:
            The created MultiUnit object.
        """
        return self._request(
            "POST",
            "multiunits",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=MultiUnit
        )

    async def acreate(self, payload: MultiUnitCreate) -> MultiUnit:
        """
        Asynchronously creates a new multi-unit.

        Args:
            payload: A MultiUnitCreate object with the multi-unit's details.

        Returns:
            The created MultiUnit object.
        """
        return await self._arequest(
            "POST",
            "multiunits",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=MultiUnit
        )

    def update(self, uid: str, payload: MultiUnitUpdate) -> MultiUnit:
        """
        Updates an existing multi-unit.

        Args:
            uid: The unique identifier of the multi-unit to update.
            payload: A MultiUnitUpdate object with the details to update.

        Returns:
            The updated MultiUnit object.
        """
        return self._request(
            "PUT",
            f"multiunits/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=MultiUnit
        )

    async def aupdate(self, uid: str, payload: MultiUnitUpdate) -> MultiUnit:
        """
        Asynchronously updates an existing multi-unit.

        Args:
            uid: The unique identifier of the multi-unit to update.
            payload: A MultiUnitUpdate object with the details to update.

        Returns:
            The updated MultiUnit object.
        """
        return await self._arequest(
            "PUT",
            f"multiunits/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=MultiUnit
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific multi-unit by its UID.

        Args:
            uid: The unique identifier of the multi-unit to delete.
        """
        self._request(
            "DELETE",
            f"multiunits/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific multi-unit by its UID.

        Args:
            uid: The unique identifier of the multi-unit to delete.
        """
        await self._arequest(
            "DELETE",
            f"multiunits/{uid}"
        )