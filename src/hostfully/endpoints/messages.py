"""
This module provides a class for interacting with the Messages endpoint of the
Hostfully API.
"""
import json
from typing import List, Optional
from .base import BaseResource
from ..models.message import Message, MessageCreate
from ..models.api_wrapper import APIListResponse


class MessagesResource(BaseResource):
    """
    A class to interact with the Messages endpoint of the Hostfully API.
    """

    def list(
        self,
        thread_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Message]:
        """
        Retrieves a paginated list of all messages for a specific thread.
        """
        params = {"threadUid": thread_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "messages",
            params=params,
            response_model=Message,
            is_list_response=True
        )

    async def alist(
        self,
        thread_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Message]:
        """
        Asynchronously retrieves a paginated list of all messages for a thread.
        """
        params = {"threadUid": thread_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "messages",
            params=params,
            response_model=Message,
            is_list_response=True
        )

    def get(self, message_uid: str) -> Message:
        """
        Retrieves a single message by its UID.

        Args:
            message_uid: The unique identifier of the message.

        Returns:
            A Message object.
        """
        return self._request(
            "GET",
            f"messages/{message_uid}",
            response_model=Message
        )

    async def aget(self, message_uid: str) -> Message:
        """
        Asynchronously retrieves a single message by its UID.

        Args:
            message_uid: The unique identifier of the message.

        Returns:
            A Message object.
        """
        return await self._arequest(
            "GET",
            f"messages/{message_uid}",
            response_model=Message
        )

    def create(self, payload: MessageCreate) -> Message:
        """
        Creates (sends) a new message in a thread.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "messages",
            json=payload_dict,
            response_model=Message
        )

    async def acreate(self, payload: MessageCreate) -> Message:
        """
        Asynchronously creates (sends) a new message in a thread.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "messages",
            json=payload_dict,
            response_model=Message
        )
