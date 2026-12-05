"""
This module provides a class for interacting with the Direct Booking Site (DBS)
endpoint of the Hostfully API.
"""
from .base import BaseResource
from ..models.dbs import DbsSettings, DbsSettingsUpdate


class DbsResource(BaseResource):
    """
    A class to interact with the DBS endpoint of the Hostfully API.
    """
    def get_settings(self) -> DbsSettings:
        """
        Retrieves the DBS settings.

        Returns:
            A DbsSettings object.
        """
        return self._request(
            "GET",
            "dbs",
            response_model=DbsSettings
        )

    async def aget_settings(self) -> DbsSettings:
        """
        Asynchronously retrieves the DBS settings.

        Returns:
            A DbsSettings object.
        """
        return await self._arequest(
            "GET",
            "dbs",
            response_model=DbsSettings
        )

    def update_settings(self, payload: DbsSettingsUpdate) -> DbsSettings:
        """
        Updates the DBS settings.

        Args:
            payload: A DbsSettingsUpdate object with the settings to update.

        Returns:
            The updated DbsSettings object.
        """
        # FIX: Use model_dump with by_alias=True to ensure camelCase keys.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return self._request(
            "PUT",
            "dbs",
            json=payload_dict,
            response_model=DbsSettings
        )

    async def aupdate_settings(self, payload: DbsSettingsUpdate) -> DbsSettings:
        """
        Asynchronously updates the DBS settings.

        Args:
            payload: A DbsSettingsUpdate object with the settings to update.

        Returns:
            The updated DbsSettings object.
        """
        # FIX: Use model_dump with by_alias=True for the async method as well.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return await self._arequest(
            "PUT",
            "dbs",
            json=payload_dict,
            response_model=DbsSettings
        )
