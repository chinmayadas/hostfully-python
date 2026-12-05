"""
Unit tests for the Direct Booking Site (DBS) endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import Client, AsyncClient
from hostfully.config import Settings
from hostfully.models.dbs import DbsSettings, DbsSettingsUpdate

# A sample DBS settings object returned from the API
SAMPLE_DBS_JSON = {
    "isActive": True,
    "domain": "https://my.agency.com",
    "websiteTitle": "My Awesome Agency",
    "websiteDescription": "The best vacation rentals.",
    "contactEmail": "contact@agency.com",
    "theme": "modern",
    "logoUrl": "https://link.to/logo.png",
    "faviconUrl": "https://link.to/favicon.ico",
    "headerCode": "<script>console.log('header');</script>",
    "footerCode": "<script>console.log('footer');</script>",
    "customCss": "body { background-color: #fff; }"
}

def test_get_dbs_settings(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `get_settings` method for the DBS endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/dbs",
        json=SAMPLE_DBS_JSON
    )

    dbs_settings = client.dbs.get_settings()

    assert isinstance(dbs_settings, DbsSettings)
    assert dbs_settings.is_active is True
    assert dbs_settings.website_title == "My Awesome Agency"

@pytest.mark.asyncio
async def test_aget_dbs_settings(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `aget_settings` method for the DBS endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    
    httpx_mock.add_response(
        url=f"{settings.effective_base_url}/api/{settings.api_version}/dbs",
        json=SAMPLE_DBS_JSON
    )

    dbs_settings = await async_client.dbs.aget_settings()

    assert isinstance(dbs_settings, DbsSettings)
    assert dbs_settings.domain == "https://my.agency.com"
    
    await async_client.aclose()

def test_update_dbs_settings(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the synchronous `update_settings` method for the DBS endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    client = Client(settings=settings)
    update_payload = DbsSettingsUpdate(website_title="My New Agency Title")
    
    httpx_mock.add_response(
        method="PUT",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/dbs",
        json={**SAMPLE_DBS_JSON, "websiteTitle": "My New Agency Title"},
        match_json={"websiteTitle": "My New Agency Title"}
    )

    updated_settings = client.dbs.update_settings(payload=update_payload)

    assert isinstance(updated_settings, DbsSettings)
    assert updated_settings.website_title == "My New Agency Title"

@pytest.mark.asyncio
async def test_aupdate_dbs_settings(httpx_mock: HTTPXMock, monkeypatch):
    """
    Tests the asynchronous `aupdate_settings` method for the DBS endpoint.
    """
    monkeypatch.setenv("HOSTFULLY_SANDBOX_MODE", "true")
    settings = Settings(api_key="test-key")
    async_client = AsyncClient(settings=settings)
    update_payload = DbsSettingsUpdate(is_active=False)
    
    httpx_mock.add_response(
        method="PUT",
        url=f"{settings.effective_base_url}/api/{settings.api_version}/dbs",
        json={**SAMPLE_DBS_JSON, "isActive": False},
        match_json={"isActive": False}
    )

    updated_settings = await async_client.dbs.aupdate_settings(payload=update_payload)

    assert isinstance(updated_settings, DbsSettings)
    assert updated_settings.is_active is False
    
    await async_client.aclose()
