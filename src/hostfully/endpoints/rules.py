"""
This module provides a class for interacting with the general Rules
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.rule import (
    Rule,
    RuleCreate,
    RuleUpdate
)
from ..models.api_wrapper import APIListResponse


class RulesResource(BaseResource):
    """
    A class to interact with the Rules endpoint.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Rule]:
        """
        Retrieves a paginated list of all general rules.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Rule objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "rules",
            params=params or None,
            response_model=Rule,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Rule]:
        """
        Asynchronously retrieves a paginated list of all general rules.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Rule objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "rules",
            params=params or None,
            response_model=Rule,
            is_list_response=True
        )

    def get(self, uid: str) -> Rule:
        """
        Retrieves a single rule by its UID.

        Args:
            uid: The unique identifier of the rule.

        Returns:
            A Rule object.
        """
        return self._request(
            "GET",
            f"rules/{uid}",
            response_model=Rule
        )

    async def aget(self, uid: str) -> Rule:
        """
        Asynchronously retrieves a single rule by its UID.

        Args:
            uid: The unique identifier of the rule.

        Returns:
            A Rule object.
        """
        return await self._arequest(
            "GET",
            f"rules/{uid}",
            response_model=Rule
        )

    def create(self, payload: RuleCreate) -> Rule:
        """
        Creates a new rule.

        Args:
            payload: A RuleCreate object with the rule's details.

        Returns:
            The created Rule object.
        """
        return self._request(
            "POST",
            "rules",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Rule
        )

    async def acreate(self, payload: RuleCreate) -> Rule:
        """
        Asynchronously creates a new rule.

        Args:
            payload: A RuleCreate object with the rule's details.

        Returns:
            The created Rule object.
        """
        return await self._arequest(
            "POST",
            "rules",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Rule
        )

    def update(self, uid: str, payload: RuleUpdate) -> Rule:
        """
        Updates an existing rule.

        Args:
            uid: The unique identifier of the rule to update.
            payload: A RuleUpdate object with the details to update.

        Returns:
            The updated Rule object.
        """
        return self._request(
            "PUT",
            f"rules/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Rule
        )

    async def aupdate(self, uid: str, payload: RuleUpdate) -> Rule:
        """
        Asynchronously updates an existing rule.

        Args:
            uid: The unique identifier of the rule to update.
            payload: A RuleUpdate object with the details to update.

        Returns:
            The updated Rule object.
        """
        return await self._arequest(
            "PUT",
            f"rules/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Rule
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific rule by its UID.

        Args:
            uid: The unique identifier of the rule to delete.
        """
        self._request(
            "DELETE",
            f"rules/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific rule by its UID.

        Args:
            uid: The unique identifier of the rule to delete.
        """
        await self._arequest(
            "DELETE",
            f"rules/{uid}"
        )