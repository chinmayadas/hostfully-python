"""
Decides whether the live tests may run: only against the Hostfully sandbox.

Kept separate from conftest.py so the offline suite can test it
(tests/test_live_guard.py) without network access or credentials.
"""
from typing import Optional

from hostfully.config import SANDBOX_BASE_URL, Settings

# The only destinations the live tests may send requests to.
SANDBOX_ORIGINS = frozenset({SANDBOX_BASE_URL})


def sandbox_refusal(settings: Settings) -> Optional[str]:
    """Returns why the live tests must not run with these settings, or None if they may."""
    if not settings.sandbox_mode:
        return "live tests only run in sandbox mode: set HOSTFULLY_SANDBOX_MODE=true"
    if settings.base_url:
        return "live tests do not accept a base_url override: unset HOSTFULLY_BASE_URL so requests go to the sandbox host"
    if settings.effective_base_url not in SANDBOX_ORIGINS:
        return f"refusing to send live requests to {settings.effective_base_url}: not an approved sandbox host"
    return None
