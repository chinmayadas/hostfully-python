"""
This module provides a class for interacting with the Jobs endpoint of the
Hostfully API.
"""
import json
from typing import List, Optional
from .base import BaseResource
from ..models.job import Job, JobCreate, JobUpdate
from ..models.api_wrapper import APIListResponse


class JobsResource(BaseResource):
    """
    A class to interact with the Jobs endpoint of the Hostfully API.
    """
    def list(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Job]:
        """
        Retrieves a paginated list of all jobs for a specific property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Job objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return self._request(
            "GET",
            "jobs",
            params=params,
            response_model=Job,
            is_list_response=True
        )

    async def alist(
        self,
        property_uid: str,
        limit: Optional[int] = None,
        starting_after: Optional[str] = None
    ) -> APIListResponse[Job]:
        """
        Asynchronously retrieves a paginated list of all jobs for a property.

        Args:
            property_uid: The unique identifier of the property.
            limit (Optional): The number of results to return per page.
            starting_after (Optional): The cursor for the next page of results.

        Returns:
            An APIListResponse object containing a list of Job objects
            and pagination metadata.
        """
        params = {"propertyUid": property_uid}
        if limit:
            params["limit"] = limit
        if starting_after:
            params["startingAfter"] = starting_after

        return await self._arequest(
            "GET",
            "jobs",
            params=params,
            response_model=Job,
            is_list_response=True
        )

    def get(self, uid: str) -> Job:
        """
        Retrieves a single job by its UID.

        Args:
            uid: The unique identifier of the job.

        Returns:
            A Job object.
        """
        return self._request(
            "GET",
            f"jobs/{uid}",
            response_model=Job
        )

    async def aget(self, uid: str) -> Job:
        """
        Asynchronously retrieves a single job by its UID.

        Args:
            uid: The unique identifier of the job.

        Returns:
            A Job object.
        """
        return await self._arequest(
            "GET",
            f"jobs/{uid}",
            response_model=Job
        )

    def create(self, payload: JobCreate) -> Job:
        """
        Creates a new job.

        Args:
            payload: A JobCreate object with the job's details.

        Returns:
            The created Job object.
        """
        # FIX: Use model_dump_json to correctly serialize date objects to strings,
        # then load back into a dict for httpx.
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_none=True)
        payload_dict = json.loads(payload_json_str)
        return self._request(
            "POST",
            "jobs",
            json=payload_dict,
            response_model=Job
        )

    async def acreate(self, payload: JobCreate) -> Job:
        """
        Asynchronously creates a new job.

        Args:
            payload: A JobCreate object with the job's details.

        Returns:
            The created Job object.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_none=True)
        payload_dict = json.loads(payload_json_str)
        return await self._arequest(
            "POST",
            "jobs",
            json=payload_dict,
            response_model=Job
        )

    def update(self, uid: str, payload: JobUpdate) -> Job:
        """
        Updates an existing job.

        Args:
            uid: The unique identifier of the job to update.
            payload: A JobUpdate object with the details to update.

        Returns:
            The updated Job object.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_unset=True)
        payload_dict = json.loads(payload_json_str)
        return self._request(
            "PUT",
            f"jobs/{uid}",
            json=payload_dict,
            response_model=Job
        )

    async def aupdate(self, uid: str, payload: JobUpdate) -> Job:
        """
        Asynchronously updates an existing job.

        Args:
            uid: The unique identifier of the job to update.
            payload: A JobUpdate object with the details to update.

        Returns:
            The updated Job object.
        """
        payload_json_str = payload.model_dump_json(by_alias=True, exclude_unset=True)
        payload_dict = json.loads(payload_json_str)
        return await self._arequest(
            "PUT",
            f"jobs/{uid}",
            json=payload_dict,
            response_model=Job
        )

    def delete(self, uid: str) -> None:
        """
        Deletes a specific job by its UID.

        Args:
            uid: The unique identifier of the job to delete.
        """
        self._request(
            "DELETE",
            f"jobs/{uid}"
        )

    async def adelete(self, uid: str) -> None:
        """
        Asynchronously deletes a specific job by its UID.

        Args:
            uid: The unique identifier of the job to delete.
        """
        await self._arequest(
            "DELETE",
            f"jobs/{uid}"
        )
