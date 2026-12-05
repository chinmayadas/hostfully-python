"""
Group (multi-room) bookings, new in Hostfully API v3.3.

Lists the group bookings of a multi-unit property and shows each main lead
with its sub-leads (one per booked room).

    export HOSTFULLY_API_KEY=...  HOSTFULLY_SANDBOX_MODE=true  PROPERTY_UID=...
    python examples/group_bookings.py
"""
import datetime
from typing import List

from hostfully import Client, HostfullyException
from hostfully.models import LeadApiV3GroupBookingDto

try:
    from _env import require_env
except ImportError:  # imported as examples._env by the tests
    from examples._env import require_env


def run(client: Client, property_uid: str, check_in_from: datetime.date) -> List[LeadApiV3GroupBookingDto]:
    bookings = client.group_bookings.list_all(property_uid=property_uid, check_in_from=check_in_from)
    print(f"{len(bookings)} group booking(s) checking in from {check_in_from}")
    for main_lead in bookings:
        print(f"Group {main_lead.group_uid}: main lead {main_lead.uid} ({main_lead.status})")
        # The full group, including every sub-lead, by group UID:
        group = client.group_bookings.get(main_lead.group_uid)
        for sub in group.sub_leads or []:
            print(f"  room: lead {sub.uid}, property {sub.property_uid}, unit {sub.unit_uid}")
    return bookings


def main() -> int:
    env = require_env("PROPERTY_UID")
    try:
        with Client() as client:  # v3.3 is the default API version
            run(client, env["PROPERTY_UID"], datetime.date.today())
    except HostfullyException as e:
        print(f"Hostfully API error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
