"""
Unit tests for the Employees endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.employee import Employee, EmployeeCreate
from hostfully.models.api_wrapper import APIListResponse

# A sample employee object returned from the API
SAMPLE_EMPLOYEE_JSON = {
    "uid": "emp-123",
    "firstName": "John",
    "lastName": "Doe",
    "email": "john.doe@example.com",
    "role": "Manager",
    "phoneNumber": "555-123-4567",
    "active": True
}

def test_list_employees(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `list` method for the employees endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/employees",
        json=[SAMPLE_EMPLOYEE_JSON]
    )

    response = client.employees.list()

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Employee)
    assert response.data[0].first_name == "John"

@pytest.mark.asyncio
async def test_alist_employees(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `alist` method for the employees endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/employees",
        json=[SAMPLE_EMPLOYEE_JSON]
    )

    response = await async_client.employees.alist()

    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], Employee)
    
    await async_client.aclose()

def test_get_employee(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `get` method for a single employee.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    employee_uid = "emp-123"
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/employees/{employee_uid}",
        json=SAMPLE_EMPLOYEE_JSON
    )

    employee = client.employees.get(uid=employee_uid)

    assert isinstance(employee, Employee)
    assert employee.uid == employee_uid
    assert employee.email == "john.doe@example.com"

def test_create_employee(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `create` method for an employee.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    create_payload = EmployeeCreate(
        first_name="Jane",
        last_name="Doe",
        email="jane.doe@example.com",
        role="Staff"
    )
    
    # The mock response should include all fields the final model expects
    mock_response = {
        "uid": "emp-456",
        "firstName": "Jane",
        "lastName": "Doe",
        "email": "jane.doe@example.com",
        "role": "Staff",
        "phoneNumber": None,
        "active": True
    }

    httpx_mock.add_response(
        method="POST",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/employees",
        json=mock_response,
        match_json=create_payload.model_dump(by_alias=True, exclude_none=True)
    )

    new_employee = client.employees.create(payload=create_payload)

    assert isinstance(new_employee, Employee)
    assert new_employee.uid == "emp-456"
    assert new_employee.first_name == "Jane"

def test_delete_employee(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `delete` method for an employee.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    employee_uid = "emp-123"
    
    httpx_mock.add_response(
        method="DELETE",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/employees/{employee_uid}",
        status_code=204
    )

    response = client.employees.delete(uid=employee_uid)
    assert response is None
