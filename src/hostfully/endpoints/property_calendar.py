"""
This module provides a class for interacting with the Property Calendar
endpoint of the Hostfully API.
"""
from datetime import date
from typing import List, Optional
from .base import BaseResource
from ..models.property_calendar import PropertyCalendar
from ..models.api_wrapper import APIListResponse


class PropertyCalendarResource(BaseResource):
    """
    A class to interact with the Property Calendar endpoint.
    """
    def get(
        self,
        property_uid: str,
        from_date: date,
        to_date: date,
        availability_comments: Optional[bool] = None
    ) -> PropertyCalendar:
        """
        Retrieves the calendar for a single property within a required date range.

        Args:
            property_uid: The unique identifier of the property.
            from_date: The start date for the calendar range (YYYY-MM-DD).
            to_date: The end date for the calendar range (YYYY-MM-DD).
            availability_comments (Optional): Set to True to include comments.

        Returns:
            A PropertyCalendar object.
        """
        params = {
            "from": from_date.isoformat(),
            "to": to_date.isoformat()
        }
        if availability_comments is not None:
            params["availabilityComments"] = str(availability_comments).lower()

        return self._request(
            "GET",
            f"property-calendar/{property_uid}",
            params=params,
            response_model=PropertyCalendar
        )

    async def aget(
        self,
        property_uid: str,
        from_date: date,
        to_date: date,
        availability_comments: Optional[bool] = None
    ) -> PropertyCalendar:
        """
        Asynchronously retrieves the calendar for a single property.

        Args:
            property_uid: The unique identifier of the property.
            from_date: The start date for the calendar range (YYYY-MM-DD).
            to_date: The end date for the calendar range (YYYY-MM-DD).
            availability_comments (Optional): Set to True to include comments.

        Returns:
            A PropertyCalendar object.
        """
        params = {
            "from": from_date.isoformat(),
            "to": to_date.isoformat()
        }
        if availability_comments is not None:
            params["availabilityComments"] = str(availability_comments).lower()

        return await self._arequest(
            "GET",
            f"property-calendar/{property_uid}",
            params=params,
            response_model=PropertyCalendar
        )

    def list(
        self,
        properties_uids: List[str],
        from_date: date,
        to_date: date,
        availability_comments: Optional[bool] = None
    ) -> APIListResponse[PropertyCalendar]:
        """
        Retrieves the calendars for multiple properties in a single call.

        Args:
            properties_uids: A list of property UIDs.
            from_date: The start date for the calendar range (YYYY-MM-DD).
            to_date: The end date for the calendar range (YYYY-MM-DD).
            availability_comments (Optional): Set to True to include comments.

        Returns:
            An APIListResponse object containing a list of PropertyCalendar objects.
        """
        params = {
            "propertiesUids": ",".join(properties_uids),
            "from": from_date.isoformat(),
            "to": to_date.isoformat()
        }
        if availability_comments is not None:
            params["availabilityComments"] = str(availability_comments).lower()

        return self._request(
            "GET",
            "property-calendar",
            params=params,
            response_model=PropertyCalendar,
            is_list_response=True
        )

    async def alist(
        self,
        properties_uids: List[str],
        from_date: date,
        to_date: date,
        availability_comments: Optional[bool] = None
    ) -> APIListResponse[PropertyCalendar]:
        """
        Asynchronously retrieves the calendars for multiple properties.

        Args:
            properties_uids: A list of property UIDs.
            from_date: The start date for the calendar range (YYYY-MM-DD).
            to_date: The end date for the calendar range (YYYY-MM-DD).
            availability_comments (Optional): Set to True to include comments.

        Returns:
            An APIListResponse object containing a list of PropertyCalendar objects.
        """
        params = {
            "propertiesUids": ",".join(properties_uids),
            "from": from_date.isoformat(),
            "to": to_date.isoformat()
        }
        if availability_comments is not None:
            params["availabilityComments"] = str(availability_comments).lower()

        return await self._arequest(
            "GET",
            "property-calendar",
            params=params,
            response_model=PropertyCalendar,
            is_list_response=True
        )
