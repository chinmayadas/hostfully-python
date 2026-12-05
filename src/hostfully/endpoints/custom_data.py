"""
This module provides a class for interacting with the Custom Data endpoint of the
Hostfully API.
"""
from typing import Optional
from .base import BaseResource
from ..models.custom_data import CustomData, CustomDataUpdate

class CustomDataResource(BaseResource):
    """
    A class to interact with the Custom Data endpoint of the Hostfully API.
    """
    def get(self, property_uid: Optional[str] = None, lead_uid: Optional[str] = None) -> CustomData:
        """
        Retrieves custom data for a specific property or lead.

        Args:
            property_uid (Optional): The unique identifier of the property.
            lead_uid (Optional): The unique identifier of the lead.

        Returns:
            A CustomData object.
        """
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if lead_uid:
            params["leadUid"] = lead_uid
        
        # FIX: Removed leading slash from path to prevent double slashes in URL
        return self._request("GET", "custom-data", params=params, response_model=CustomData)

    async def aget(self, property_uid: Optional[str] = None, lead_uid: Optional[str] = None) -> CustomData:
        """
        Asynchronously retrieves custom data for a specific property or lead.

        Args:
            property_uid (Optional): The unique identifier of the property.
            lead_uid (Optional): The unique identifier of the lead.

        Returns:
            A CustomData object.
        """
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if lead_uid:
            params["leadUid"] = lead_uid
            
        # FIX: Removed leading slash from path
        return await self._arequest("GET", "custom-data", params=params, response_model=CustomData)

    def update(self, payload: CustomDataUpdate, property_uid: Optional[str] = None, lead_uid: Optional[str] = None) -> CustomData:
        """
        Updates custom data for a specific property or lead.

        Args:
            payload: A CustomDataUpdate object with the data to update.
            property_uid (Optional): The unique identifier of the property.
            lead_uid (Optional): The unique identifier of the lead.

        Returns:
            The updated CustomData object.
        """
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if lead_uid:
            params["leadUid"] = lead_uid
        
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        
        return self._request(
            "PUT", 
            "custom-data", 
            params=params, 
            json=payload_dict, 
            response_model=CustomData
        )

    async def aupdate(self, payload: CustomDataUpdate, property_uid: Optional[str] = None, lead_uid: Optional[str] = None) -> CustomData:
        """
        Asynchronously updates custom data for a specific property or lead.

        Args:
            payload: A CustomDataUpdate object with the data to update.
            property_uid (Optional): The unique identifier of the property.
            lead_uid (Optional): The unique identifier of the lead.

        Returns:
            The updated CustomData object.
        """
        params = {}
        if property_uid:
            params["propertyUid"] = property_uid
        if lead_uid:
            params["leadUid"] = lead_uid
            
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)

        return await self._arequest(
            "PUT", 
            "custom-data", 
            params=params, 
            json=payload_dict, 
            response_model=CustomData
        )
