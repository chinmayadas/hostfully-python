"""
This module provides a class for interacting with the Message Threads
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.thread import Thread
from ..models.api_wrapper import APIListResponse


class ThreadsResource(BaseResource):
    """
    A class to interact with the Message Threads endpoint.
    """

    def list(
        self,
        property_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Thread]:
        """
        Retrieves a paginated list of all message threads.
        """
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "threads",
            params=params or None,
            response_model=Thread,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: Optional[str] = None,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Thread]:
        """
        Asynchronously retrieves a paginated list of all message threads.
        """
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "threads",
            params=params or None,
            response_model=Thread,
            is_list_response=True
        )

    def get(self, thread_uid: str) -> Thread:
        """
        Retrieves a single message thread by its UID.

        Args:
            thread_uid: The unique identifier of the thread.

        Returns:
            A Thread object.
        """
        return self._request(
            "GET",
            f"threads/{thread_uid}",
            response_model=Thread
        )

    async def aget(self, thread_uid: str) -> Thread:
        """
        Asynchronously retrieves a single message thread by its UID.

        Args:
            thread_uid: The unique identifier of the thread.

        Returns:
            A Thread object.
        """
        return await self._arequest(
            "GET",
            f"threads/{thread_uid}",
            response_model=Thread
        )
