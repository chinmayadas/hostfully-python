"""
This module provides a class for interacting with the Employees endpoint of the
Hostfully API.
"""
from typing import List, Optional
from .base import BaseResource
from ..models.employee import Employee, EmployeeCreate, EmployeeUpdate
from ..models.api_wrapper import APIListResponse


class EmployeesResource(BaseResource):
    """
    A class to interact with the Employees endpoint of the Hostfully API.
    """
    def list(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Employee]:
        """
        Retrieves a paginated list of all employees.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Employee objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "employees",
            params=params or None,
            response_model=Employee,
            is_list_response=True
        )

    async def alist(
        self,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Employee]:
        """
        Asynchronously retrieves a paginated list of all employees.

        Args:
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Employee objects
            and pagination metadata.
        """
        params = {}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "employees",
            params=params or None,
            response_model=Employee,
            is_list_response=True
        )

    def get(self, uid: str) -> Employee:
        """
        Retrieves a single employee by their UID.

        Args:
            uid: The unique identifier of the employee.

        Returns:
            An Employee object.
        """
        return self._request(
            "GET",
            f"employees/{uid}",
            response_model=Employee
        )

    async def aget(self, uid: str) -> Employee:
        """
        Asynchronously retrieves a single employee by their UID.

        Args:
            uid: The unique identifier of the employee.

        Returns:
            An Employee object.
        """
        return await self._arequest(
            "GET",
            f"employees/{uid}",
            response_model=Employee
        )

    def create(self, payload: EmployeeCreate) -> Employee:
        """
        Creates a new employee.

        Args:
            payload: An EmployeeCreate object with the employee's details.

        Returns:
            The created Employee object.
        """
        # FIX: Use model_dump with by_alias=True to ensure camelCase keys.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return self._request(
            "POST",
            "employees",
            json=payload_dict,
            response_model=Employee
        )

    async def acreate(self, payload: EmployeeCreate) -> Employee:
        """
        Asynchronously creates a new employee.

        Args:
            payload: An EmployeeCreate object with the employee's details.

        Returns:
            The created Employee object.
        """
        # FIX: Use model_dump with by_alias=True for the async method as well.
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_none=True)
        return await self._arequest(
            "POST",
            "employees",
            json=payload_dict,
            response_model=Employee
        )

    def update(self, uid: str, payload: EmployeeUpdate) -> Employee:
        """
        Updates an existing employee.

        Args:
            uid: The unique identifier of the employee to update.
            payload: An EmployeeUpdate object with the details to update.

        Returns:
            The updated Employee object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return self._request(
            "PUT",
            f"employees/{uid}",
            json=payload_dict,
            response_model=Employee
        )

    async def aupdate(self, uid: str, payload: EmployeeUpdate) -> Employee:
        """
        Asynchronously updates an existing employee.

        Args:
            uid: The unique identifier of the employee to update.
            payload: An EmployeeUpdate object with the details to update.

        Returns:
            The updated Employee object.
        """
        payload_dict = payload.model_dump(mode="json", by_alias=True, exclude_unset=True)
        return await self._arequest(
            "PUT",
            f"employees/{uid}",
            json=payload_dict,
            response_model=Employee
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific employee by their UID.

        Args:
            uid: The unique identifier of the employee to delete.
        """
        self._request(
            "DELETE",
            f"employees/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific employee by their UID.

        Args:
            uid: The unique identifier of the employee to delete.
        """
        await self._arequest(
            "DELETE",
            f"employees/{uid}"
        )
