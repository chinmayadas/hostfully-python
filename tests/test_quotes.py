"""
Unit tests for the Quotes endpoint resource.
"""
import pytest
from pytest_httpx import HTTPXMock

from hostfully import AsyncClient, Client
from hostfully.config import Settings
from hostfully.models.quote import Quote, QuoteCreate

SETTINGS = Settings(api_key="test-key", sandbox_mode=True)
QUOTES_URL = f"{SETTINGS.effective_base_url}/api/{SETTINGS.api_version}/quotes"

QUOTE_PAYLOAD = QuoteCreate(
    property_uid="prop-123",
    check_in_date="2025-01-01",
    check_out_date="2025-01-05",
    number_of_adults=2,
    number_of_children=0,
    notes="Test quote",
)

# The exact JSON body the SDK must send (camelCase keys, no nulls).
EXPECTED_REQUEST_JSON = {
    "propertyUid": "prop-123",
    "checkInDate": "2025-01-01",
    "checkOutDate": "2025-01-05",
    "numberOfAdults": 2,
    "numberOfChildren": 0,
    "notes": "Test quote",
}

SAMPLE_QUOTE_JSON = {
    "rent": {
        "rentNetPrice": 400.0,
        "rentBreakdowns": [
            {"nightlyAmount": 100.0, "nightlyDate": "2025-01-01", "nightlyBaseAmount": 100.0}
        ],
        "extraGuestsNetPrice": 0.0,
        "extraGuestsBaseNetPrice": 0.0,
        "listPrice": 400.0,
        "discount": None,
        "netPrice": 400.0,
        "taxationRate": 0.0,
        "taxAmount": 0.0,
        "grossPrice": 400.0,
        "rentBasePrice": 400.0,
        "rentBaseNetPrice": 400.0,
        "rateMultiplier": None,
        "rateMultiplierAmount": 0.0,
        "pricingRuleAmountApplied": 0.0,
    },
    "securityDeposit": 0.0,
    "includeSecurityDepositInTotal": False,
    "fees": {
        "cleaningFee": {"netPrice": 100.0, "taxationRate": 0.0, "taxAmount": 0.0, "grossPrice": 100.0},
        "otherFees": [],
        "totalFeeAmount": 100.0,
    },
    "services": [],
    "adjustments": [],
    "adjustmentItems": [],
    "totalAmount": 500.0,
    "totalWithoutDiscount": 500.0,
    "currency": "USD",
    "currencySymbol": "$",
    "overrides": {
        "fees": {"cleaningFee": {"netPrice": 100.0, "taxationRate": 0.0}, "otherFees": []},
    },
    "totalTaxAmount": 0.0,
    "totalPrice": 500.0,
}


def test_create_quote(httpx_mock: HTTPXMock):
    httpx_mock.add_response(
        method="POST", url=QUOTES_URL, match_json=EXPECTED_REQUEST_JSON, json=SAMPLE_QUOTE_JSON
    )

    with Client(settings=SETTINGS) as client:
        quote = client.quotes.create(QUOTE_PAYLOAD)

    assert isinstance(quote, Quote)
    assert quote.total_amount == 500.0
    assert quote.fees.cleaning_fee.gross_price == 100.0


@pytest.mark.asyncio
async def test_acreate_quote(httpx_mock: HTTPXMock):
    httpx_mock.add_response(
        method="POST", url=QUOTES_URL, match_json=EXPECTED_REQUEST_JSON, json=SAMPLE_QUOTE_JSON
    )

    async with AsyncClient(settings=SETTINGS) as client:
        quote = await client.quotes.acreate(QUOTE_PAYLOAD)

    assert isinstance(quote, Quote)
    assert quote.currency == "USD"
