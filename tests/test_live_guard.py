"""
Offline tests for the live-test guard: the live suite must only ever reach the sandbox.
"""
import pytest

from hostfully.config import PRODUCTION_BASE_URL, SANDBOX_BASE_URL, Settings

from .live.guard import sandbox_refusal


def settings(**kwargs) -> Settings:
    return Settings(api_key="k", **kwargs)


def test_sandbox_mode_without_override_is_allowed():
    assert sandbox_refusal(settings(sandbox_mode=True)) is None


@pytest.mark.parametrize("kwargs", [
    {},                                                         # production by default
    {"sandbox_mode": False},
    {"sandbox_mode": True, "base_url": PRODUCTION_BASE_URL},    # override wins over sandbox mode
    {"sandbox_mode": False, "base_url": SANDBOX_BASE_URL},      # sandbox host, but not in sandbox mode
    {"sandbox_mode": True, "base_url": SANDBOX_BASE_URL},       # any override is refused
    {"sandbox_mode": True, "base_url": "http://localhost:8080"},
])
def test_everything_else_is_refused(kwargs):
    assert sandbox_refusal(settings(**kwargs)) is not None
