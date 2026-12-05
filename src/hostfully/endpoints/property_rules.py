"""
This module provides a class for interacting with the Property Rules
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.property_rule import (
    PropertyRule,
    PropertyRuleCreate,
    PropertyRuleUpdate
)
from ..models.api_wrapper import APIListResponse


class PropertyRulesResource(BaseResource):
    """
    A class to interact with the Property Rules endpoint.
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
    ) -> APIListResponse[PropertyRule]:
        """Returns a single list of all reviews from all pages."""
        params = self._prepare_list_params(
            property_uid, agency_uid, limit, updatedsince=updatedsince
        )
        return super()._list_all(
            "GET", "property-rules", response_model=PropertyRule, params=params
        )

    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PropertyRule]:
        """
        Retrieves a paginated list of all rules for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PropertyRule
            objects and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "property-rules",
            params=params,
            response_model=PropertyRule,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PropertyRule]:
        """
        Asynchronously retrieves a paginated list of all rules for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PropertyRule
            objects and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "property-rules",
            params=params,
            response_model=PropertyRule,
            is_list_response=True
        )

    def create(self, payload: PropertyRuleCreate) -> PropertyRule:
        """
        Creates a new property rule.

        Args:
            payload: A PropertyRuleCreate object.

        Returns:
            The created PropertyRule object.
        """
        return self._request(
            "POST",
            "propertyrules",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PropertyRule
        )

    async def acreate(self, payload: PropertyRuleCreate) -> PropertyRule:
        """
        Asynchronously creates a new property rule.

        Args:
            payload: A PropertyRuleCreate object.

        Returns:
            The created PropertyRule object.
        """
        return await self._arequest(
            "POST",
            "propertyrules",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PropertyRule
        )

    def update(self, uid: str, payload: PropertyRuleUpdate) -> PropertyRule:
        """
        Updates an existing property rule.

        Args:
            uid: The unique identifier of the rule to update.
            payload: A PropertyRuleUpdate object with the details.

        Returns:
            The updated PropertyRule object.
        """
        return self._request(
            "PUT",
            f"propertyrules/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=PropertyRule
        )

    async def aupdate(self, uid: str, payload: PropertyRuleUpdate) -> PropertyRule:
        """
        Asynchronously updates an existing property rule.

        Args:
            uid: The unique identifier of the rule to update.
            payload: A PropertyRuleUpdate object with the details.

        Returns:
            The updated PropertyRule object.
        """
        return await self._arequest(
            "PUT",
            f"propertyrules/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=PropertyRule
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific property rule by its UID.

        Args:
            uid: The unique identifier of the rule to delete.
        """
        self._request(
            "DELETE",
            f"propertyrules/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific property rule by its UID.

        Args:
            uid: The unique identifier of the rule to delete.
        """
        await self._arequest(
            "DELETE",
            f"propertyrules/{uid}"
        )