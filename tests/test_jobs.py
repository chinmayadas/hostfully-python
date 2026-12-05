"""
Unit tests for the Jobs endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock
from datetime import date, datetime
import json

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.job import Job, JobCreate, JobUpdate
from hostfully.models.api_wrapper import APIListResponse

# A sample job object returned from the API
SAMPLE_JOB_JSON = {
    "uid": "job-123",
    "propertyUid": "prop-456",
    "summary": "Fix leaky faucet",
    "status": "OPEN",
    "description": "The kitchen faucet is dripping.",
    "dueDate": "2025-12-01",
    "assigneeUid": "emp-789",
    "createdDate": "2024-01-01T12:00:00Z",
    "updatedDate": "2024-01-01T12:00:00Z",
    "createdByUid": "emp-001",
    "updatedByUid": "emp-001"
}

def test_list_jobs(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the jobs endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/jobs?propertyUid={property_uid}",
        json=[SAMPLE_JOB_JSON]
    )

    response = client.jobs.list(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Job)
    assert response.data[0].summary == "Fix leaky faucet"

@pytest.mark.asyncio
async def test_alist_jobs(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the jobs endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    property_uid = "prop-456"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/jobs?propertyUid={property_uid}",
        json=[SAMPLE_JOB_JSON]
    )

    response = await async_client.jobs.alist(property_uid=property_uid)

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    
    await async_client.aclose()

def test_get_job(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `get` method for a single job.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    job_uid = "job-123"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/jobs/{job_uid}",
        json=SAMPLE_JOB_JSON
    )

    job = client.jobs.get(uid=job_uid)

    assert isinstance(job, Job)
    assert job.uid == job_uid
    assert job.due_date == date(2025, 12, 1)

def test_create_job(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for a job.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = JobCreate(
        property_uid="prop-789",
        summary="Mow the lawn",
        status="OPEN"
    )
    
    # The match_json must use strings for dates, just like the client will send.
    match_payload = json.loads(create_payload.model_dump_json(by_alias=True, exclude_none=True))
    
    mock_response = {
        "uid": "job-456",
        **match_payload,
        "createdDate": "2024-01-01T12:00:00Z",
        "updatedDate": "2024-01-01T12:00:00Z",
        "createdByUid": "emp-001",
        "updatedByUid": "emp-001"
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/jobs",
        json=mock_response,
        match_json=match_payload
    )

    new_job = client.jobs.create(payload=create_payload)

    assert isinstance(new_job, Job)
    assert new_job.uid == "job-456"
    assert new_job.summary == "Mow the lawn"
