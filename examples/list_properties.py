"""
List every property of an agency, page by page and all at once.

    export HOSTFULLY_API_KEY=...  HOSTFULLY_SANDBOX_MODE=true  AGENCY_UID=...
    python examples/list_properties.py
"""
from typing import List

from hostfully import Client, HostfullyException
from hostfully.models import PropertiesApi3ResponseDto

try:
    from _env import require_env
except ImportError:  # imported as examples._env by the tests
    from examples._env import require_env


def run(client: Client, agency_uid: str, page_size: int = 50) -> List[PropertiesApi3ResponseDto]:
    # One page at a time: follow pagination.end_cursor while has_next_page is true.
    cursor = None
    page_number = 0
    while True:
        page = client.properties.list(agency_uid=agency_uid, limit=page_size, cursor=cursor)
        page_number += 1
        print(f"Page {page_number}: {len(page.data)} properties")
        if not page.pagination.has_next_page:
            break
        cursor = page.pagination.end_cursor

    # Or let the SDK follow the cursor for you.
    properties = client.properties.list_all(agency_uid=agency_uid, limit=page_size)
    for prop in properties:
        print(f"  {prop.uid}  {prop.name}")
    print(f"Total: {len(properties)} properties")
    return properties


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
