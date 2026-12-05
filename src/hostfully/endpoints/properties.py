"""
This module provides a class for interacting with the Properties endpoint of the
Hostfully API.
"""
import json
from typing import List, Optional
from .base import BaseResource
from ..models.property import Property, PropertyCreate, PropertyUpdate
from ..models.api_wrapper import APIListResponse


class PropertiesResource(BaseResource):
    """
    A class to interact with the Properties endpoint of the Hostfully API.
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
    ) -> APIListResponse[Property]:
        """Returns a single list of all leads from all pages."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._list_all(
            "GET", "properties", response_model=Property, params=params
        )

    def list(
        self,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None
    ) -> APIListResponse[Property]:
        """
        Retrieves a paginated list of properties, optionally filtered by agency.
        """
        params = {}
        if agency_uid:
            params["agencyUid"] = agency_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after
        if updatedsince:
            params["updatedsince"] = updatedsince

        return self._request(
            "GET",
            "properties",
            params=params or None,
            response_model=Property,
            is_list_response=True
        )

    async def alist(
        self,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Property]:
        """
        Asynchronously retrieves a paginated list of properties.
        """
        params = {}
        if agency_uid:
            params["agencyUid"] = agency_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "properties",
            params=params or None,
            response_model=Property,
            is_list_response=True
        )

    def get(self, uid: str) -> Property:
        """
        Retrieves a single property by its UID.
        """
        return self._request(
            "GET",
            f"properties/{uid}",
            response_model=Property
        )

    async def aget(self, uid: str) -> Property:
        """
        Asynchronously retrieves a single property by its UID.
        """
        return await self._arequest(
            "GET",
            f"properties/{uid}",
            response_model=Property
        )

    def create(self, payload: PropertyCreate) -> Property:
        """
        Creates a new property.
        """
        # FIX: Use model_dump_json to correctly serialize dates and other types.
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_none=True)
        payload_dict = json.loads(payload_json_str)
        return self._request(
            "POST",
            "properties",
            json=payload_dict,
            response_model=Property
        )

    async def acreate(self, payload: PropertyCreate) -> Property:
        """
        Asynchronously creates a new property.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_none=True)
        payload_dict = json.loads(payload_json_str)
        return await self._arequest(
            "POST",
            "properties",
            json=payload_dict,
            response_model=Property
        )

    def update(self, uid: str, payload: PropertyUpdate) -> Property:
        """
        Updates an existing property.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_unset=True)
        payload_dict = json.loads(payload_json_str)
        return self._request(
            "PUT",
            f"properties/{uid}",
            json=payload_dict,
            response_model=Property
        )

    async def aupdate(self, uid: str, payload: PropertyUpdate) -> Property:
        """
        Asynchronously updates an existing property.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_unset=True)
        payload_dict = json.loads(payload_json_str)
        return await self._arequest(
            "PUT",
            f"properties/{uid}",
            json=payload_dict,
            response_model=Property
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific property by its UID.
        """
        self._request(
            "DELETE",
            f"properties/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific property by its UID.
        """
        await self._arequest(
            "DELETE",
            f"properties/{uid}"
        )
