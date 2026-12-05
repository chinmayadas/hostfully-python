"""
Custom Exception Hierarchy for the Hostfully Python SDK.

This module defines a set of custom exceptions that are raised by the client
to signal various types of errors. By providing a clear exception hierarchy,
users of this SDK can write specific `try...except` blocks to handle different
failure scenarios gracefully, such as authentication failures, rate limiting,
or server-side issues.

All exceptions inherit from a common `HostfullyException` base class, which is
enhanced to include detailed request information for easier debugging.
"""
import re
from http import HTTPStatus
from typing import Optional, Any


CREDENTIAL_HEADERS = ("X-HOSTFULLY-APIKEY", "Authorization")


def _redact_credentials(response: Any) -> None:
    """
    Blanks the credential headers of the request kept on an exception, so that
    error trackers or logs that serialize exceptions never record them. The
    request has already been sent, so this does not affect it.
    """
    headers = getattr(getattr(response, "request", None), "headers", None)
    if headers is None:
        return
    for name in CREDENTIAL_HEADERS:
        if name in headers:
            headers[name] = "[redacted]"


_ERROR_UID = re.compile(r"[0-9A-Za-z-]{1,64}")
_ERROR_CODE = re.compile(r"[A-Z][A-Z0-9_]{1,63}")


class HostfullyException(Exception):
    """
    Base exception for all errors raised by the hostfully-python SDK.

    This allows users to catch any SDK-specific error with a single
    `except HostfullyException:` block. It is enhanced to include request
    context in the error message.

    Attributes:
        message (str): The primary error message. For API errors it is written by
            the SDK ("HTTP 404 Not Found (CODE)") unless raw details are enabled,
            in which case it is Hostfully's own message.
        http_method (str, optional): The HTTP method of the failed request (e.g., 'GET', 'POST').
        url (str, optional): The full URL of the failed request.
        response (Any, optional): The raw `httpx` response object, if available.
    """

    def __init__(
        self,
        message: str,
        http_method: Optional[str] = None,
        url: Optional[str] = None,
        response: Optional[Any] = None,
        raw_details: bool = True,
    ):
        self.message = message
        self.http_method = http_method
        self.url = url
        self.response = response
        _redact_credentials(response)
        self.status_code: Optional[int] = getattr(response, "status_code", None)
        # For network failures: the httpx error type (e.g. "ConnectError"), without its details.
        self.error_type: Optional[str] = None
        # Hostfully's error identifier; quote it when contacting Hostfully support.
        self.error_uid: Optional[str] = None
        self.body: Any = None

        # Hostfully returns errors as {"uid": ..., "apiErrorMessage": ...} or
        # {"uid": ..., "apiErrorCode": ...}; prefer that over the generic message.
        try:
            if response is not None and response.content:
                self.body = response.json()
        except (ValueError, AttributeError):
            pass
        self.error_code: Optional[str] = None
        # Hostfully's own free-text message. Only set with raw details: it is
        # upstream text that may echo request data (e.g. guest details).
        self.api_message: Optional[str] = None
        if isinstance(self.body, dict):
            uid, code = self.body.get("uid"), self.body.get("apiErrorCode")
            # Only keep values that look like identifiers / codes; anything else is
            # treated as free text (Hostfully sometimes puts sentences in apiErrorCode).
            self.error_uid = uid if isinstance(uid, str) and _ERROR_UID.fullmatch(uid) else None
            self.error_code = code if isinstance(code, str) and _ERROR_CODE.fullmatch(code) else None
            if raw_details:
                for key in ("apiErrorMessage", "apiErrorCode", "error", "message"):
                    if self.body.get(key):
                        self.api_message = str(self.body[key])
                        self.message = self.api_message
                        break
        if not raw_details:
            # SDK-controlled message: the status and reason, plus Hostfully's error code.
            if self.status_code and self.status_code >= 400:
                # The standard phrase for the code, not the server's status line (upstream text).
                try:
                    reason = HTTPStatus(self.status_code).phrase
                except ValueError:
                    reason = ""
                self.message = f"HTTP {self.status_code} {reason}".strip()
            if self.error_code:
                self.message = f"{self.message} ({self.error_code})"
            # Keep only the safe, parsed fields; the raw response and body may hold guest data.
            self.response = None
            self.body = None

        super().__init__(self.message)

    def __str__(self) -> str:
        """Provide a detailed error message including the request context for debugging."""
        text = self.message
        if self.status_code:
            text = f"[{self.status_code}] {text}"
        if self.error_uid:
            text += f" (error uid: {self.error_uid})"
        if self.http_method and self.url:
            text += f"\nRequest: {self.http_method} {self.url}"
        return text


class AuthenticationError(HostfullyException):
    """
    Raised for authentication or authorization failures (HTTP 401, 403).

    This typically indicates an issue with the provided API key, such as it being
    invalid, expired, or lacking the necessary permissions for the requested operation.
    """
    def __init__(self, message: str = "Authentication failed. Please check your API key.", **kwargs):
        super().__init__(message, **kwargs)


class PermissionDeniedError(AuthenticationError):
    """
    Raised for HTTP 403: the credentials are valid but may not access the resource.

    Hostfully also answers 403 (rather than 404) for UIDs that do not exist,
    since it cannot tell you whether a resource you cannot see exists.
    Subclasses AuthenticationError, so ``except AuthenticationError`` still catches it.
    """
    def __init__(self, message: str = "Access to the requested resource is not allowed.", **kwargs):
        super().__init__(message, **kwargs)


class RateLimitError(HostfullyException):
    """
    Raised when the Hostfully API rate limit has been exceeded (HTTP 429).

    The Hostfully API has usage quotas. If you make too many requests in a given
    timeframe, you will receive this error. The SDK does not automatically handle
    retries, so this should be caught and handled with a backoff strategy.
    """
    def __init__(self, message: str = "API rate limit exceeded. Please wait before making new requests.", **kwargs):
        super().__init__(message, **kwargs)


class InvalidRequestError(HostfullyException):
    """
    Raised for client-side errors indicating a problem with the request (HTTP 4xx).

    This corresponds to errors like 400 Bad Request (e.g., invalid parameters,
    malformed JSON) or 404 Not Found (e.g., requesting a resource with a UID
    that does not exist). The error message from the API will often contain
    details about which field was invalid.
    """
    def __init__(self, message: str = "The request was invalid or malformed.", **kwargs):
        super().__init__(message, **kwargs)


class ServerError(HostfullyException):
    """
    Raised for server-side errors on the Hostfully platform (HTTP 5xx).

    This indicates a problem on Hostfully's end. These errors are often
    transient and may be resolved by retrying the request after a short delay.
    """
    def __init__(self, message: str = "An error occurred on Hostfully's servers.", **kwargs):
        super().__init__(message, **kwargs)


class APITimeoutError(HostfullyException):
    """
    Raised when a request to the Hostfully API times out.

    This is a wrapper around `httpx.TimeoutException` to provide a consistent
    exception type for the SDK user. It indicates a network issue or that the
    Hostfully API is slow to respond.
    """
    def __init__(self, message: str = "The request to the Hostfully API timed out.", **kwargs):
        super().__init__(message, **kwargs)


class APIConfigurationError(HostfullyException):
    """
    Raised for configuration-related issues on the client side.

    This error is raised *before* an API request is made if the SDK is
    misconfigured. Examples include failing to load a required resource module
    due to an import error or providing an invalid API version format.
    """
    def __init__(self, message: str = "The SDK is not configured correctly.", **kwargs):
        super().__init__(message, **kwargs)


class APIVersionMismatchError(HostfullyException):
    """
    Raised if the configured API version does not match the account's actual version.

    The Hostfully API is stateful, and an account is locked to a specific version.
    This exception can be raised if a check reveals a mismatch between the SDK's
    configuration and the account's state on the Hostfully platform.
    """
    def __init__(self, message: str = "Configured API version does not match the account's version.", **kwargs):
        super().__init__(message, **kwargs)


class UnsupportedAPIVersionError(APIConfigurationError):
    """
    Raised when the configured Hostfully API version is unknown to the SDK or
    has been removed from it. See ``hostfully.versions`` for the policy.
    """
    def __init__(self, message: str = "Unsupported Hostfully API version.", **kwargs):
        super().__init__(message, **kwargs)


class UnexpectedResponseError(HostfullyException):
    """
    Raised when the API answers with something the SDK can't use: an unexpected
    redirect, a body that isn't the documented shape, or data that fails
    validation. ``validation_errors`` lists the failing fields (without their values).
    """
    def __init__(self, message: str = "Unexpected response from the API.", **kwargs):
        super().__init__(message, **kwargs)
        self.validation_errors: Optional[list] = None
