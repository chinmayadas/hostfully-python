"""
Lead lifecycle: create a booking, read it, update the guest, cancel it.

Run this against the sandbox: it creates real data.

    export HOSTFULLY_API_KEY=...  HOSTFULLY_SANDBOX_MODE=true  AGENCY_UID=...  PROPERTY_UID=...
    python examples/manage_leads.py
"""
import datetime

from hostfully import Client, HostfullyException
from hostfully.models import (
    LeadApiV3_1CreationDto,
    LeadApiV3_1Dto,
    LeadApiV3PatchDto,
    LeadGuestInformationForCreationApiV3Dto,
    LeadGuestInformationForPatchApiV3Dto,
)

try:
    from _env import require_env
except ImportError:  # imported as examples._env by the tests
    from examples._env import require_env


def run(client: Client, agency_uid: str, property_uid: str, check_in: datetime.date) -> LeadApiV3_1Dto:
    lead = client.leads.create(LeadApiV3_1CreationDto(
        agency_uid=agency_uid,
        property_uid=property_uid,
        status="BOOKED",
        check_in_local_date=check_in,
        check_out_local_date=check_in + datetime.timedelta(days=3),
        guest_information=LeadGuestInformationForCreationApiV3Dto(
            first_name="Ada", last_name="Lovelace", email="ada@example.com", adult_count=2,
        ),
        notes="Created by the hostfully-python example",
    ))
    print(f"Created lead {lead.uid} ({lead.status})")

    lead = client.leads.get(lead.uid)
    print(f"Fetched lead {lead.uid}: {lead.check_in_local_date_time} -> {lead.check_out_local_date_time}")

    lead = client.leads.patch(lead.uid, LeadApiV3PatchDto(
        guest_information=LeadGuestInformationForPatchApiV3Dto(phone_number="+15125550100"),
    ))
    print(f"Updated guest phone on lead {lead.uid}")

    upcoming = client.leads.list(property_uid=property_uid, check_in_from=check_in, limit=10)
    print(f"{len(upcoming.data)} lead(s) checking in from {check_in}")

    client.leads.cancel(lead.uid)
    print(f"Cancelled lead {lead.uid}")
    return lead


def main() -> int:
    env = require_env("AGENCY_UID", "PROPERTY_UID")
    check_in = datetime.date.today() + datetime.timedelta(days=60)
    try:
        with Client() as client:
            run(client, env["AGENCY_UID"], env["PROPERTY_UID"], check_in)
    except HostfullyException as e:
        print(f"Hostfully API error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
