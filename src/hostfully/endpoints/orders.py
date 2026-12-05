"""
This module provides a class for interacting with the Orders
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.order import (
    Order,
    OrderCreate,
    OrderUpdate, OrderResponse
)
from ..models.api_wrapper import APIListResponse


class OrdersResource(BaseResource):
    """
    A class to interact with the Orders endpoint.
    """
    def list(
        self,
        booking_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Order]:
        """
        Retrieves a paginated list of all orders for a specific booking.

        Args:
            booking_uid: The unique identifier of the booking.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Order objects
            and pagination metadata.
        """
        params = {"bookingUid": booking_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "orders",
            params=params,
            response_model=Order,
            is_list_response=True
        )

    async def alist(
        self,
        booking_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Order]:
        """
        Asynchronously retrieves a paginated list of all orders for a booking.

        Args:
            booking_uid: The unique identifier of the booking.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Order objects
            and pagination metadata.
        """
        params = {"bookingUid": booking_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "orders",
            params=params,
            response_model=Order,
            is_list_response=True
        )

    def get(self, uid: str) -> Order:
        """
        Retrieves a single order by its UID.

        Args:
            uid: The unique identifier of the order.

        Returns:
            An Order object.
        """
        return self._request(
            "GET",
            f"orders?leadUid={uid}",
            response_model=OrderResponse
        )

    async def aget(self, uid: str) -> Order:
        """
        Asynchronously retrieves a single order by its UID.

        Args:
            uid: The unique identifier of the order.

        Returns:
            An Order object.
        """
        return await self._arequest(
            "GET",
            f"orders/{uid}",
            response_model=Order
        )

    def create(self, payload: OrderCreate) -> Order:
        """
        Creates a new order for a booking.

        Args:
            payload: An OrderCreate object with the order's details.

        Returns:
            The created Order object.
        """
        return self._request(
            "POST",
            "orders",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Order
        )

    async def acreate(self, payload: OrderCreate) -> Order:
        """
        Asynchronously creates a new order for a booking.

        Args:
            payload: An OrderCreate object with the order's details.

        Returns:
            The created Order object.
        """
        return await self._arequest(
            "POST",
            "orders",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Order
        )

    def update(self, uid: str, payload: OrderUpdate) -> Order:
        """
        Updates an existing order.

        Args:
            uid: The unique identifier of the order to update.
            payload: An OrderUpdate object with the details to update.

        Returns:
            The updated Order object.
        """
        return self._request(
            "PUT",
            f"orders/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Order
        )

    async def aupdate(self, uid: str, payload: OrderUpdate) -> Order:
        """
        Asynchronously updates an existing order.

        Args:
            uid: The unique identifier of the order to update.
            payload: An OrderUpdate object with the details to update.

        Returns:
            The updated Order object.
        """
        return await self._arequest(
            "PUT",
            f"orders/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=Order
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific order by its UID.

        Args:
            uid: The unique identifier of the order to delete.
        """
        self._request(
            "DELETE",
            f"orders/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific order by its UID.

        Args:
            uid: The unique identifier of the order to delete.
        """
        await self._arequest(
            "DELETE",
            f"orders/{uid}"
        )