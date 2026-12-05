"""
Create a property, add an amenity, then clean both up.

Run this against the sandbox: it creates and deletes real data.

    export HOSTFULLY_API_KEY=...  HOSTFULLY_SANDBOX_MODE=true  AGENCY_UID=...
    python examples/create_property.py
"""
from typing import Optional

from hostfully import Client, HostfullyException
from hostfully.models import (
    AmenityAddingApi3Dto,
    PropertiesCreationApi3Dto,
    PropertyAddressApi3Dto,
    PropertyAvailabilitySettingApi3Dto,
)

try:
    from _env import require_env
except ImportError:  # imported as examples._env by the tests
    from examples._env import require_env


def run(client: Client, agency_uid: str, keep: bool = False) -> Optional[str]:
    payload = PropertiesCreationApi3Dto(
        name="SDK example: 2BR apartment",
        agency_uid=agency_uid,
        property_type="CONDO",
        listing_type="ENTIREHOME",
        business_type="STANDALONE_PROPERTY",
        is_active=False,
        bedrooms=2,
        beds=3,
        bathrooms="1",
        address=PropertyAddressApi3Dto(
            address="1 Example Street", city="Austin", state="TX", zip_code="78701", country_code="US",
        ),
        availability=PropertyAvailabilitySettingApi3Dto(base_guests=2, max_guests=4, minimum_stay=2),
    )
    prop = client.properties.create(payload)
    print(f"Created property {prop.uid}")
    amenity_uid = None
    try:
        amenity = client.amenities.create(AmenityAddingApi3Dto(property_uid=prop.uid, amenity="HAS_WIFI"))
        amenity_uid = amenity.uid
        print(f"Added amenity {amenity.amenity} ({amenity.uid})")
    finally:
        if not keep:
            if amenity_uid:
                client.amenities.delete(amenity_uid)
            client.properties.delete(prop.uid)
            print("Cleaned up the example property")
    return prop.uid


def main() -> int:
    env = require_env("AGENCY_UID")
    try:
        with Client() as client:
            run(client, env["AGENCY_UID"])
    except HostfullyException as e:
        print(f"Hostfully API error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
