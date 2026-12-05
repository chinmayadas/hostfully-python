"""
Fetch one property with its descriptions and amenities.

    export HOSTFULLY_API_KEY=...  HOSTFULLY_SANDBOX_MODE=true  PROPERTY_UID=...
    python examples/get_property.py
"""
from typing import Any, Dict

from hostfully import Client, HostfullyException, InvalidRequestError

try:
    from _env import require_env
except ImportError:  # imported as examples._env by the tests
    from examples._env import require_env


def run(client: Client, property_uid: str) -> Dict[str, Any]:
    prop = client.properties.get(property_uid)
    print(f"{prop.name} ({prop.uid})")
    if prop.address:
        print(f"  {prop.address.address}, {prop.address.city}, {prop.address.country_code}")

    descriptions = client.property_descriptions.list(property_uid=property_uid)
    for description in descriptions.data:
        print(f"  Description [{description.locale}]: {description.name}")

    amenities = client.amenities.list(property_uid=property_uid)
    print(f"  Amenities: {', '.join(a.amenity for a in amenities.data) or 'none'}")
    return {"property": prop, "descriptions": descriptions.data, "amenities": amenities.data}


def main() -> int:
    env = require_env("PROPERTY_UID")
    try:
        with Client() as client:
            run(client, env["PROPERTY_UID"])
    except InvalidRequestError as e:
        print(f"Property not found or request invalid: {e}")
        return 1
    except HostfullyException as e:
        print(f"Hostfully API error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
