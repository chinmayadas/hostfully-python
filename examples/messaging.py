"""
Read a lead's conversation and reply to it (API v3.2+ messaging).

    export HOSTFULLY_API_KEY=...  HOSTFULLY_SANDBOX_MODE=true  LEAD_UID=...
    python examples/messaging.py "Thanks, see you soon!"
"""
import sys
from typing import Optional

from hostfully import Client, HostfullyException
from hostfully.models import MessageCreationApi3_2Dto, MessageSavingContentApi3Dto

try:
    from _env import require_env
except ImportError:  # imported as examples._env by the tests
    from examples._env import require_env


def run(client: Client, lead_uid: str, reply: Optional[str] = None):
    threads = client.threads.list(lead_uid=lead_uid)
    print(f"{len(threads.data)} thread(s) for lead {lead_uid}")

    messages = client.messages.list_all(lead_uid=lead_uid)
    for message in messages:
        print(f"  [{message.created_utc_date_time}] {message.sender_type}: {(message.content.text or '')[:60]}"
              if message.content else f"  {message.uid}")

    if reply:
        sent = client.messages.create(MessageCreationApi3_2Dto(
            lead_uid=lead_uid,
            thread_uid=threads.data[0].uid if threads.data else None,
            type="DIRECT_MESSAGE",
            content=MessageSavingContentApi3Dto(text=reply),
        ))
        print(f"Sent message {sent.uid}")
        return sent
    return messages


def main() -> int:
    env = require_env("LEAD_UID")
    reply = sys.argv[1] if len(sys.argv) > 1 else None
    try:
        with Client() as client:
            run(client, env["LEAD_UID"], reply)
    except HostfullyException as e:
        print(f"Hostfully API error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
