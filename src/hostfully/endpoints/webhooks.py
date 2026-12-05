"""
This module provides a class for interacting with the Webhooks endpoint of
the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.webhook import Webhook, WebhookCreate
from ..models.api_wrapper import APIListResponse


class WebhooksResource(BaseResource):
    """
    A class to interact with the Webhooks endpoint of the Hostfully API.
    """
    def list(
        self,
        agency_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Webhook]:
        """
        Retrieves a paginated list of all webhooks for a specific agency.

        Args:
            agency_uid: The unique identifier of the agency.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Webhook objects
            and pagination metadata.
        """
        params = {"agencyUid": agency_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "webhooks",
            params=params,
            response_model=Webhook,
            is_list_response=True
        )

    async def alist(
        self,
        agency_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Webhook]:
        """
        Asynchronously retrieves a paginated list of all webhooks for an agency.

        Args:
            agency_uid: The unique identifier of the agency.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Webhook objects
            and pagination metadata.
        """
        params = {"agencyUid": agency_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "webhooks",
            params=params,
            response_model=Webhook,
            is_list_response=True
        )

    def create(self, payload: WebhookCreate) -> Webhook:
        """
        Creates a new webhook.

        Args:
            payload: A WebhookCreate object containing the details of the
                     webhook to be created.

        Returns:
            The created Webhook object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        
        return self._request(
            "POST",
            "webhooks",
            json=payload_dict,
            response_model=Webhook
        )

    async def acreate(self, payload: WebhookCreate) -> Webhook:
        """
        Asynchronously creates a new webhook.

        Args:
            payload: A WebhookCreate object containing the details of the
                     webhook to be created.

        Returns:
            The created Webhook object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)

        return await self._arequest(
            "POST",
            "webhooks",
            json=payload_dict,
            response_model=Webhook
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific webhook by its UID.

        Args:
            uid: The unique identifier of the webhook to delete.
        """
        self._request(
            "DELETE",
            f"webhooks/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific webhook by its UID.

        Args:
            uid: The unique identifier of the webhook to delete.
        """
        await self._arequest(
            "DELETE",
            f"webhooks/{uid}"
        )