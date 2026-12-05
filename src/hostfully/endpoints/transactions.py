"""
This module provides a class for interacting with the Transactions
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.transaction import Transaction, TransactionCreate
from ..models.api_wrapper import APIListResponse


class TransactionsResource(BaseResource):
    """
    A class to interact with the Transactions endpoint.
    """
    def list(
        self,
        order_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Transaction]:
        """
        Retrieves a paginated list of all transactions for a specific order.

        Args:
            order_uid: The unique identifier of the order.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Transaction
            objects and pagination metadata.
        """
        params = {"orderUid": order_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "transactions",
            params=params,
            response_model=Transaction,
            is_list_response=True
        )

    async def alist(
        self,
        order_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Transaction]:
        """
        Asynchronously retrieves a paginated list of transactions for an order.

        Args:
            order_uid: The unique identifier of the order.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Transaction
            objects and pagination metadata.
        """
        params = {"orderUid": order_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "transactions",
            params=params,
            response_model=Transaction,
            is_list_response=True
        )

    def create(self, payload: TransactionCreate) -> Transaction:
        """
        Creates a new transaction for an order.

        Args:
            payload: A TransactionCreate object with the transaction details.

        Returns:
            The created Transaction object.
        """
        return self._request(
            "POST",
            "transactions",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Transaction
        )

    async def acreate(self, payload: TransactionCreate) -> Transaction:
        """
        Asynchronously creates a new transaction for an order.

        Args:
            payload: A TransactionCreate object with the transaction details.

        Returns:
            The created Transaction object.
        """
        return await self._arequest(
            "POST",
            "transactions",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=Transaction
        )