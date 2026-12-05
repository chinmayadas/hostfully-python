"""
This module provides a class for interacting with the Property Pricing Rules
endpoint of the Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.property_pricing_rule import (
    PropertyPricingRule,
    PropertyPricingRuleCreate,
    PropertyPricingRuleUpdate,
    PropertyPricingRules
)
from ..models.api_wrapper import APIListResponse


class PropertyPricingRulesResource(BaseResource):
    """
    A class to interact with the Property Pricing Rules endpoint.
    """
    def get(self, property_uid: str) -> PropertyPricingRules:
        """
        Retrieves all pricing rules for a specific property.
        Uses the endpoint: GET /api/v3.2/property-pricing-rules/{propertyUid}

        Args:
            property_uid: The unique identifier of the property.

        Returns:
            A PropertyPricingRules object containing the pricing rules data.
        """
        return self._request(
            "GET",
            f"property-pricing-rules/{property_uid}",
            response_model=PropertyPricingRules
        )

    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> dict:
        """
        Retrieves a paginated list of all pricing rules for a specific property.
        This method uses the get method internally and formats the response.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            A dictionary containing the pricing rules data in the expected format.
        """
        # Use the get method and format the response
        response = self.get(property_uid)
        
        # Convert to dict and extract pricing rules
        response_dict = response.model_dump(mode="json", by_alias=True)
        pricing_rules = response_dict.get('pricingRules', [])
        
        # Convert to the expected format
        return {
            'data': pricing_rules,
            'metadata': {},
            'paging': {}
        }

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[PropertyPricingRule]:
        """
        Asynchronously retrieves a paginated list of pricing rules for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of PropertyPricingRule
            objects and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "propertypricingrules",
            params=params,
            response_model=PropertyPricingRule,
            is_list_response=True
        )

    def create(self, payload: PropertyPricingRuleCreate) -> PropertyPricingRule:
        """
        Creates a new property pricing rule.

        Args:
            payload: A PropertyPricingRuleCreate object.

        Returns:
            The created PropertyPricingRule object.
        """
        return self._request(
            "POST",
            "propertypricingrules",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PropertyPricingRule
        )

    async def acreate(self, payload: PropertyPricingRuleCreate) -> PropertyPricingRule:
        """
        Asynchronously creates a new property pricing rule.

        Args:
            payload: A PropertyPricingRuleCreate object.

        Returns:
            The created PropertyPricingRule object.
        """
        return await self._arequest(
            "POST",
            "propertypricingrules",
            json=payload.model_dump(mode="json", by_alias=True),
            response_model=PropertyPricingRule
        )

    def update(self, uid: str, payload: PropertyPricingRuleUpdate) -> PropertyPricingRule:
        """
        Updates an existing property pricing rule.

        Args:
            uid: The unique identifier of the rule to update.
            payload: A PropertyPricingRuleUpdate object with the details.

        Returns:
            The updated PropertyPricingRule object.
        """
        return self._request(
            "PUT",
            f"propertypricingrules/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=PropertyPricingRule
        )

    async def aupdate(self, uid: str, payload: PropertyPricingRuleUpdate) -> PropertyPricingRule:
        """
        Asynchronously updates an existing property pricing rule.

        Args:
            uid: The unique identifier of the rule to update.
            payload: A PropertyPricingRuleUpdate object with the details.

        Returns:
            The updated PropertyPricingRule object.
        """
        return await self._arequest(
            "PUT",
            f"propertypricingrules/{uid}",
            json=payload.model_dump(mode="json", by_alias=True, exclude_unset=True),
            response_model=PropertyPricingRule
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific property pricing rule by its UID.

        Args:
            uid: The unique identifier of the rule to delete.
        """
        self._request(
            "DELETE",
            f"propertypricingrules/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific property pricing rule by its UID.

        Args:
            uid: The unique identifier of the rule to delete.
        """
        await self._arequest(
            "DELETE",
            f"propertypricingrules/{uid}"
        )