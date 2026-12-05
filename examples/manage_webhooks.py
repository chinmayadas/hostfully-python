"""
Register a webhook for new bookings, list the agency's webhooks, then remove it.

    export HOSTFULLY_API_KEY=...  HOSTFULLY_SANDBOX_MODE=true  AGENCY_UID=...  CALLBACK_URL=https://...
    python examples/manage_webhooks.py
"""
from typing import List

from hostfully import Client, HostfullyException
from hostfully.models import WebhookApi3ResponseDto, WebhookSavingApi3Dto

try:
    from _env import require_env
except ImportError:  # imported as examples._env by the tests
    from examples._env import require_env


def run(client: Client, agency_uid: str, callback_url: str, keep: bool = False) -> List[WebhookApi3ResponseDto]:
    webhook = client.webhooks.create(WebhookSavingApi3Dto(
        agency_uid=agency_uid,
        object_uid=agency_uid,  # agency-level events use the agency UID as the object
        event_type="NEW_BOOKING",
        webhook_type="POST_JSON",
        callback_url=callback_url,
    ))
    print(f"Registered webhook {webhook.uid} for {webhook.event_type}")
    try:
        webhooks = client.webhooks.list(agency_uid=agency_uid).data
        for w in webhooks:
            print(f"  {w.uid}  {w.event_type:<24} -> {w.callback_url}")
    finally:
        if not keep:
            client.webhooks.delete(webhook.uid)
            print(f"Removed webhook {webhook.uid}")
    return webhooks


def main() -> int:
    env = require_env("AGENCY_UID", "CALLBACK_URL")
    try:
        with Client() as client:
            run(client, env["AGENCY_UID"], env["CALLBACK_URL"])
    except HostfullyException as e:
        print(f"Hostfully API error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
