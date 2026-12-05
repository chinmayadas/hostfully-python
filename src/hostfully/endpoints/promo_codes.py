"""
This module provides a class for interacting with the Promo Codes
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.promo_code import (
    PromoCode,
    PromoCodeCreate,
    PromoCodeUpdate
)
from ..models.api_wrapper import APIListResponse


class PromoCodesResource(BaseResource):
    """
    A class to interact with the Promo Codes endpoint.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        agency_uid: Optional[str] = None
    ) -> APIListResponse[PromoCode]:
        """
        Retrieves a paginated list of all promo codes.
        Uses the endpoint: GET /api/v3.2/promo-codes

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.
            agency_uid (Optional): Filter by agency UID.

        Returns:
            An APIListResponse object containing a list of PromoCode
            objects and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after
        if agency_uid:
            params["agencyUid"] = agency_uid

        return self._request(
            "GET",
            "promo-codes",
            params=params,
            response_model=PromoCode,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None,
        agency_uid: Optional[str] = None
    ) -> APIListResponse[PromoCode]:
        """
        Asynchronously retrieves a paginated list of all promo codes.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.
            agency_uid (Optional): Filter by agency UID.

        Returns:
            An APIListResponse object containing a list of PromoCode
            objects and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after
        if agency_uid:
            params["agencyUid"] = agency_uid

        return await self._arequest(
            "GET",
            "promo-codes",
            params=params,
            response_model=PromoCode,
            is_list_response=True
        )

    def get(self, promo_code_uid: str) -> PromoCode:
        """
        Retrieves a specific promo code by its UID.
        Uses the endpoint: GET /api/v3.2/promo-codes/{promoCodeUid}

        Args:
            promo_code_uid: The unique identifier of the promo code.

        Returns:
            A PromoCode object.
        """
        return self._request(
            "GET",
            f"promo-codes/{promo_code_uid}",
            response_model=PromoCode
        )

    async def aget(self, promo_code_uid: str) -> PromoCode:
        """
        Asynchronously retrieves a specific promo code by its UID.

        Args:
            promo_code_uid: The unique identifier of the promo code.

        Returns:
            A PromoCode object.
        """
        return await self._arequest(
            "GET",
            f"promo-codes/{promo_code_uid}",
            response_model=PromoCode
        )

    def create(self, payload: PromoCodeCreate) -> PromoCode:
        """
        Creates a new promo code.
        Uses the endpoint: POST /api/v3.2/promo-codes

        Args:
            payload: A PromoCodeCreate object.

        Returns:
            The created PromoCode object.
        """
        return self._request(
            "POST",
            "promo-codes",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PromoCode
        )

    async def acreate(self, payload: PromoCodeCreate) -> PromoCode:
        """
        Asynchronously creates a new promo code.

        Args:
            payload: A PromoCodeCreate object.

        Returns:
            The created PromoCode object.
        """
        return await self._arequest(
            "POST",
            "promo-codes",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PromoCode
        )

    def update(self, promo_code_uid: str, payload: PromoCodeUpdate) -> PromoCode:
        """
        Updates an existing promo code.
        Uses the endpoint: PUT /api/v3.2/promo-codes/{promoCodeUid}

        Args:
            promo_code_uid: The unique identifier of the promo code to update.
            payload: A PromoCodeUpdate object with the details.

        Returns:
            The updated PromoCode object.
        """
        return self._request(
            "PUT",
            f"promo-codes/{promo_code_uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=PromoCode
        )

    async def aupdate(self, promo_code_uid: str, payload: PromoCodeUpdate) -> PromoCode:
        """
        Asynchronously updates an existing promo code.

        Args:
            promo_code_uid: The unique identifier of the promo code to update.
            payload: A PromoCodeUpdate object with the details.

        Returns:
            The updated PromoCode object.
        """
        return await self._arequest(
            "PUT",
            f"promo-codes/{promo_code_uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=PromoCode
        )

    def delete(self, promo_code_uid: str) -> None:
        """
        Deletes a specific promo code by its UID.
        Uses the endpoint: DELETE /api/v3.2/promo-codes/{promoCodeUid}

        Args:
            promo_code_uid: The unique identifier of the promo code to delete.
        """
        self._request(
            "DELETE",
            f"promo-codes/{promo_code_uid}"
        )

    async def adelete(self, promo_code_uid: str) -> None:
        """
        Asynchronously deletes a specific promo code by its UID.

        Args:
            promo_code_uid: The unique identifier of the promo code to delete.
        """
        await self._arequest(
            "DELETE",
            f"promo-codes/{promo_code_uid}"
        )
