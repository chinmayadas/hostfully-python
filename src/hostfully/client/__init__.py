"""
This file marks the 'client' directory as a Python sub-package.

It allows for the organized import of client-related modules, such as the
synchronous and asynchronous client implementations, from other parts of the
SDK.
"""
# This file can be intentionally left empty.
from .async_client import AsyncClient
from .sync import Client

__all__ = ["Client", "AsyncClient"]
