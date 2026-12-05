"""
Unit tests for the custom exceptions module.
"""
import httpx
import pytest

from hostfully.exceptions import HostfullyException, InvalidRequestError

def test_hostfully_exception_basic_message():
    """
    Tests that the base HostfullyException formats its message correctly
    without request context.
    """
    exc = HostfullyException("A test error occurred.")
    assert str(exc) == "A test error occurred."

def test_hostfully_exception_with_request_context():
    """
    Tests that the base HostfullyException includes the HTTP method and URL
    in its string representation when provided.
    """
    exc = HostfullyException(
        "A test error occurred.",
        http_method="POST",
        url="https://api.hostfully.com/test"
    )
    expected_str = "A test error occurred.\nRequest: POST https://api.hostfully.com/test"
    assert str(exc) == expected_str

def test_hostfully_exception_parses_error_from_response():
    """
    Tests that the HostfullyException constructor automatically extracts the
    more specific error message from a Hostfully JSON error response.
    """
    # Simulate an httpx response with a Hostfully-style error body
    error_json = {"error": "The property UID is invalid."}
    response = httpx.Response(
        status_code=400,
        json=error_json,
        request=httpx.Request("GET", "https://api.hostfully.com/properties/invalid-uid")
    )

    exc = HostfullyException(
        "Generic client error",  # This message should be overridden
        response=response
    )

    # The exception message should be the one from the JSON body
    assert exc.message == "The property UID is invalid."

def test_subclass_exceptions_inherit_behavior():
    """
    Tests that subclasses like InvalidRequestError also benefit from the
    base class's message formatting and parsing.
    """
    error_json = {"error": "Agency UID is required."}
    response = httpx.Response(
        status_code=400,
        json=error_json,
        request=httpx.Request("GET", "https://api.hostfully.com/properties")
    )
    
    exc = InvalidRequestError(
        "Generic 400 error",
        http_method="GET",
        url="https://api.hostfully.com/properties",
        response=response
    )
    
    # The message should be parsed from the response
    assert exc.message == "Agency UID is required."
    # The string representation should include the request context
    expected_str = "Agency UID is required.\nRequest: GET https://api.hostfully.com/properties"
    assert str(exc) == expected_str
