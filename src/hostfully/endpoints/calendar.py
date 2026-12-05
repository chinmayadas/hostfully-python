from typing import List
from ..models.calendar import PropertyCalendar
from .base import BaseResource


class CalendarResource(BaseResource):
    """
    Provides methods for interacting with the Property Calendar endpoints.
    """

    def get(self, property_uid: str, start_date: str, end_date: str) -> PropertyCalendar:
        """
        Retrieves the calendar (availability and pricing) for a single property
        within a specified date range.
        """
        params = {"from": start_date, "to": end_date}
        response_data = self._request(
            "GET", f"property-calendar/{property_uid}", params=params
        )
        return PropertyCalendar.model_validate(response_data["calendar"])

    async def aget(self, property_uid: str, start_date: str, end_date: str) -> PropertyCalendar:
        """
        Asynchronously retrieves the calendar for a single property.
        """
        params = {"from": start_date, "to": end_date}
        response_data = await self._arequest(
            "GET", f"property-calendar/{property_uid}", params=params
        )
        return PropertyCalendar.model_validate(response_data["calendar"])

    def get_multiple(self, property_uids: List[str], start_date: str, end_date: str) -> List[PropertyCalendar]:
        """
        Retrieves the calendar for multiple properties.
        """
        params = {
            "propertyUids": ",".join(property_uids),
            "from": start_date,
            "to": end_date,
        }
        response_data = self._request("GET", "property-calendar", params=params)
        return [PropertyCalendar.model_validate(cal) for cal in response_data.get("calendars", [])]

    async def aget_multiple(self, property_uids: List[str], start_date: str, end_date: str) -> List[PropertyCalendar]:
        """
        Asynchronously retrieves the calendar for multiple properties.
        """
        params = {
            "propertyUids": ",".join(property_uids),
            "from": start_date,
            "to": end_date,
        }
        response_data = await self._arequest("GET", "property-calendar", params=params)
        return [PropertyCalendar.model_validate(cal) for cal in response_data.get("calendars", [])]
