"""
Unit tests for the Available Property Rules endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.available_property_rule import AvailablePropertyRule
from hostfully.models.api_wrapper import APIListResponse

# A sample available property rule object returned from the API
SAMPLE_AVAILABLE_RULE_JSON = {
    "rule": "ALLOWS_PETS",
    "channels": {"AIRBNB": True},
}

def test_list_available_property_rules(httpx_mock: HTTPXMock):
    """
    Tests the synchronous `list` method for the available property rules endpoint.
    """
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    # Mock the API response
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/available-property-rules",
        json=[SAMPLE_AVAILABLE_RULE_JSON]
    )

    # Make the API call
    response = client.available_property_rules.list()

    # Assertions
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], AvailablePropertyRule)
    assert response.data[0].rule == "ALLOWS_PETS"

@pytest.mark.asyncio
async def test_alist_available_property_rules(httpx_mock: HTTPXMock):
    """
    Tests the asynchronous `alist` method for the available property rules endpoint.
    """
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    # Mock the API response
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/available-property-rules",
        json=[SAMPLE_AVAILABLE_RULE_JSON]
    )

    # Make the API call
    response = await async_client.available_property_rules.alist()

    # Assertions
    assert isinstance(response, APIListResponse)
    assert len(response.data) == 1
    assert isinstance(response.data[0], AvailablePropertyRule)
    assert response.data[0].channels == {"AIRBNB": True}
    
    await async_client.aclose()
