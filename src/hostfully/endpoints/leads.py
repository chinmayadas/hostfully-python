"""
This module provides a class for interacting with the Leads endpoint of the
Hostfully API.
"""
import json
from typing import Any, AsyncIterator, Iterator, List, Optional
from .base import BaseResource
from ..models.lead import Lead, LeadCreate, LeadUpdate
from ..models.api_wrapper import APIListResponse


class LeadsResource(BaseResource):
    """
    A class to interact with the Leads endpoint of the Hostfully API.
    """

    # --- LISTING METHODS ---

    # NEW: A private helper to centralize parameter building.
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

    # --- LISTING METHODS ---

    # REFACTORED: Now uses the helper method.
    def list(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None
    ) -> APIListResponse[Lead]:
        """Retrieves a SINGLE paginated page of leads."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, starting_after, updatedsince
        )
        return self._request(
            "GET", "leads", params=params, response_model=Lead, is_list_response=True
        )

    # REFACTORED: Now uses the helper method.
    def list_iterator(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        updatedsince: Optional[str] = None,
    ) -> Iterator[Lead]:
        """Returns a memory-efficient iterator for all leads across all pages."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._list_iterator(
            "GET", "leads", response_model=Lead, params=params
        )

    # REFACTORED: Now uses the helper method.
    def list_all(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        updatedsince: Optional[str] = None,
    ) -> List[Lead]:
        """Returns a single list of all leads from all pages."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._list_all(
            "GET", "leads", response_model=Lead, params=params
        )

    # --- ASYNC LISTING METHODS ---

    # REFACTORED: Now uses the helper method.
    async def alist(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        updatedsince: Optional[str] = None
    ) -> APIListResponse[Lead]:
        """Asynchronously retrieves a single page of leads."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, starting_after, updatedsince
        )
        return await self._arequest(
            "GET", "leads", params=params, response_model=Lead, is_list_response=True
        )

    # REFACTORED: Now uses the helper method.
    def alist_iterator(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        updatedsince: Optional[str] = None,
    ) -> AsyncIterator[Lead]:
        """Returns a memory-efficient async iterator for all leads."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._alist_iterator(
            "GET", "leads", response_model=Lead, params=params
        )

    # REFACTORED: Now uses the helper method.
    async def alist_all(
        self,
        property_uid: Optional[str] = None,
        agency_uid: Optional[str] = None,
        limit: Optional[int] = None,
        updatedsince: Optional[str] = None,
    ) -> List[Lead]:
        """Returns a single list of all leads from all pages asynchronously."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return await super()._alist_all(
            "GET", "leads", response_model=Lead, params=params
        )

    
    # --- SINGLE-ITEM CRUD METHODS ---

    def get(self, uid: str) -> Lead:
        """
        Retrieves a single lead by its UID.

        Args:
            uid: The unique identifier of the lead.

        Returns:
            A Lead object.
        """
        return self._request(
            "GET",
            f"leads/{uid}",
            response_model=Lead
        )

    async def aget(self, uid: str) -> Lead:
        """
        Asynchronously retrieves a single lead by its UID.

        Args:
            uid: The unique identifier of the lead.

        Returns:
            A Lead object.
        """
        return await self._arequest(
            "GET",
            f"leads/{uid}",
            response_model=Lead
        )

    def create(self, payload: LeadCreate) -> Lead:
        """
        Creates a new lead.

        Args:
            payload: A LeadCreate object with the lead's details.

        Returns:
            The created Lead object.
        """
        # FIX: Use model_dump_json to correctly serialize date objects to strings,
        # then load back into a dict for httpx.
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_none=True)
        payload_dict = json.loads(payload_json_str)
        return self._request(
            "POST",
            "leads",
            json=payload_dict,
            response_model=Lead
        )

    async def acreate(self, payload: LeadCreate) -> Lead:
        """
        Asynchronously creates a new lead.

        Args:
            payload: A LeadCreate object with the lead's details.

        Returns:
            The created Lead object.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_none=True)
        payload_dict = json.loads(payload_json_str)
        return await self._arequest(
            "POST",
            "leads",
            json=payload_dict,
            response_model=Lead
        )

    def update(self, uid: str, payload: LeadUpdate) -> Lead:
        """
        Updates an existing lead.

        Args:
            uid: The unique identifier of the lead to update.
            payload: A LeadUpdate object with the details to update.

        Returns:
            The updated Lead object.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_unset=True)
        payload_dict = json.loads(payload_json_str)
        return self._request(
            "PUT",
            f"leads/{uid}",
            json=payload_dict,
            response_model=Lead
        )

    async def aupdate(self, uid: str, payload: LeadUpdate) -> Lead:
        """
        Asynchronously updates an existing lead.

        Args:
            uid: The unique identifier of the lead to update.
            payload: A LeadUpdate object with the details to update.

        Returns:
            The updated Lead object.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_unset=True)
        payload_dict = json.loads(payload_json_str)
        return await self._arequest(
            "PUT",
            f"leads/{uid}",
            json=payload_dict,
            response_model=Lead
        )

    def patch(self, uid: str, payload: LeadUpdate) -> Lead:
        """
        Partially updates an existing lead.

        Args:
            uid: The unique identifier of the lead to update.
            payload: A LeadUpdate object with the details to update.

        Returns:
            The updated Lead object.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_unset=True)
        payload_dict = json.loads(payload_json_str)
        return self._request(
            "PATCH",
            f"leads/{uid}",
            json=payload_dict,
            response_model=Lead
        )
    
    async def apatch(self, uid: str, payload: LeadUpdate) -> Lead:
        """
        Asynchronously Partially updates an existing lead.

        Args:
            uid: The unique identifier of the lead to update.
            payload: A LeadUpdate object with the details to update.

        Returns:
            The updated Lead object.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_unset=True)
        payload_dict = json.loads(payload_json_str)
        return self._arequest(
            "PATCH",
            f"leads/{uid}",
            json=payload_dict,
            response_model=Lead
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific lead by its UID.

        Args:
            uid: The unique identifier of the lead to delete.
        """
        self._request(
            "DELETE",
            f"leads/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific lead by its UID.

        Args:
            uid: The unique identifier of the lead to delete.
        """
        await self._arequest(
            "DELETE",
            f"leads/{uid}"
        )

    def cancel(self, uid: str) -> Lead:
        """Cancels a specific lead by its UID."""
        return self._request(
            "POST",
            f"leads/{uid}/cancel",
            response_model=Lead
        )

    async def acancel(self, uid: str) -> Lead:
        """Asynchronously cancels a specific lead by its UID."""
        return await self._arequest(
            "POST",
            f"leads/{uid}/cancel",
            response_model=Lead
        )
