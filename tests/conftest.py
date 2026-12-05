"""
Keeps the offline tests independent of the developer's machine: no HOSTFULLY_*
environment variables leak into them. (The SDK never reads a `.env` file
unless asked to; only the live sandbox tests, marked `live`, load one.)
"""
import os

import pytest


@pytest.fixture(autouse=True)
def _isolate_from_local_config(request, monkeypatch):
    if request.node.get_closest_marker("live"):
        return
    for name in list(os.environ):
        if name.startswith("HOSTFULLY_"):
            monkeypatch.delenv(name)
