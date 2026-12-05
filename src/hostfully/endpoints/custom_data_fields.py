"""
This module provides a class for interacting with the Custom Data Fields
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.custom_data_field import (
    CustomDataField,
    CustomDataFieldCreate,
)
from ..models.api_wrapper import APIListResponse


class CustomDataFieldsResource(BaseResource):
    """
    A class to interact with the Custom Data Fields endpoint.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[CustomDataField]:
        """
        Retrieves a paginated list of all custom data fields.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of CustomDataField
            objects and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "customdatafields",
            params=params or None,
            response_model=CustomDataField,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[CustomDataField]:
        """
        Asynchronously retrieves a paginated list of all custom data fields.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of CustomDataField
            objects and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "customdatafields",
            params=params or None,
            response_model=CustomDataField,
            is_list_response=True
        )

    def create(self, payload: CustomDataFieldCreate) -> CustomDataField:
        """
        Creates a new custom data field.

        Args:
            payload: A CustomDataFieldCreate object.

        Returns:
            The created CustomDataField object.
        """
        # FIX: Use model_dump with by_alias=True to ensure the correct JSON keys are sent.
        payload_dict = payload.model_dump(mode="json", by_alias=True)
        return self._request(
            "POST",
            "customdatafields",
            json=payload_dict,
            response_model=CustomDataField
        )

    async def acreate(self, payload: CustomDataFieldCreate) -> CustomDataField:
        """
        Asynchronously creates a new custom data field.

        Args:
            payload: A CustomDataFieldCreate object.

        Returns:
            The created CustomDataField object.
        """
        # FIX: Use model_dump with by_alias=True for the async method as well.
        payload_dict = payload.model_dump(mode="json", by_alias=True)
        return await self._arequest(
            "POST",
            "customdatafields",
            json=payload_dict,
            response_model=CustomDataField
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific custom data field by its UID.

        Args:
            uid: The unique identifier of the field to delete.
        """
        self._request(
            "DELETE",
            f"customdatafields/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific custom data field by its UID.

        Args:
            uid: The unique identifier of the field to delete.
        """
        await self._arequest(
            "DELETE",
            f"customdatafields/{uid}"
        )
