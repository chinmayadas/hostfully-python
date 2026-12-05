"""
This module provides a class for interacting with the Units
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.unit import (
    Unit,
    UnitCreate,
    UnitUpdate
)
from ..models.api_wrapper import APIListResponse


class UnitsResource(BaseResource):
    """
    A class to interact with the Units endpoint.
    """
    def list(
        self,
        multi_unit_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Unit]:
        """
        Retrieves a paginated list of all units for a specific multi-unit.

        Args:
            multi_unit_uid: The unique identifier of the multi-unit.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Unit objects
            and pagination metadata.
        """
        params = {"multiUnitUid": multi_unit_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "units",
            params=params,
            response_model=Unit,
            is_list_response=True
        )

    async def alist(
        self,
        multi_unit_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Unit]:
        """
        Asynchronously retrieves a paginated list of all units for a multi-unit.

        Args:
            multi_unit_uid: The unique identifier of the multi-unit.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Unit objects
            and pagination metadata.
        """
        params = {"multiUnitUid": multi_unit_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "units",
            params=params,
            response_model=Unit,
            is_list_response=True
        )

    def get(self, uid: str) -> Unit:
        """
        Retrieves a single unit by its UID.

        Args:
            uid: The unique identifier of the unit.

        Returns:
            A Unit object.
        """
        return self._request(
            "GET",
            f"units/{uid}",
            response_model=Unit
        )

    async def aget(self, uid: str) -> Unit:
        """
        Asynchronously retrieves a single unit by its UID.

        Args:
            uid: The unique identifier of the unit.

        Returns:
            A Unit object.
        """
        return await self._arequest(
            "GET",
            f"units/{uid}",
            response_model=Unit
        )

    def create(self, payload: UnitCreate) -> Unit:
        """
        Creates a new unit.

        Args:
            payload: A UnitCreate object with the unit's details.

        Returns:
            The created Unit object.
        """
        return self._request(
            "POST",
            "units",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Unit
        )

    async def acreate(self, payload: UnitCreate) -> Unit:
        """
        Asynchronously creates a new unit.

        Args:
            payload: A UnitCreate object with the unit's details.

        Returns:
            The created Unit object.
        """
        return await self._arequest(
            "POST",
            "units",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Unit
        )

    def update(self, uid: str, payload: UnitUpdate) -> Unit:
        """
        Updates an existing unit.

        Args:
            uid: The unique identifier of the unit to update.
            payload: A UnitUpdate object with the details to update.

        Returns:
            The updated Unit object.
        """
        return self._request(
            "PUT",
            f"units/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Unit
        )

    async def aupdate(self, uid: str, payload: UnitUpdate) -> Unit:
        """
        Asynchronously updates an existing unit.

        Args:
            uid: The unique identifier of the unit to update.
            payload: A UnitUpdate object with the details to update.

        Returns:
            The updated Unit object.
        """
        return await self._arequest(
            "PUT",
            f"units/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Unit
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific unit by its UID.

        Args:
            uid: The unique identifier of the unit to delete.
        """
        self._request(
            "DELETE",
            f"units/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific unit by its UID.

        Args:
            uid: The unique identifier of the unit to delete.
        """
        await self._arequest(
            "DELETE",
            f"units/{uid}"
        )