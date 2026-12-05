"""
Keeps the offline tests independent of the developer's machine: no `.env`
file and no HOSTFULLY_* environment variables leak into them. Only the live
sandbox tests (marked `live`) read local credentials, explicitly.
"""
import os

import pytest

from hostfully.config import Settings

# Applied at import time so that module-level Settings(...) in test files are isolated too.
Settings.model_config["env_file"] = None


@pytest.fixture(autouse=True)
def _isolate_from_local_config(request, monkeypatch):
    if request.node.get_closest_marker("live"):
        return
    for name in list(os.environ):
        if name.startswith("HOSTFULLY_"):
            monkeypatch.delenv(name)
