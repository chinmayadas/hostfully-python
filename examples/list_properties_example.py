import os
import pprint
from hostfully import Client
from hostfully.exceptions import HostfullyException

def fetch_all_agency_properties(agency_uid: str):
    """
    Initializes the Hostfully client and fetches a complete list of all
    properties for an agency, automatically handling pagination.

    Args:
        agency_uid: The unique identifier (UID) of the agency.
    """
    print(f"Attempting to fetch all properties for agency UID: {agency_uid}...")

    if not os.getenv("HOSTFULLY_API_KEY"):
        print("Error: HOSTFULLY_API_KEY environment variable not set.")
        return

    all_properties = []
    current_cursor = None
    client = Client()

    try:
        # Start a loop that will continue until all pages are fetched.
        while True:
            print(f"Fetching page with cursor: {current_cursor or 'Initial'}")

            # 1. Make the API call for the current page.
            # The 'starting_after' cursor is None on the first request.
            response = client.properties.list(
                agency_uid=agency_uid,
                starting_after=current_cursor
            )

            # 2. Add the data from the current page to our master list.
            if response.data:
                all_properties.extend(response.data)

            # 3. Check the pagination metadata to see if there's a next page.
            if response.pagination.has_next_page:
                # If yes, update the cursor to be used in the next loop iteration.
                current_cursor = response.pagination.end_cursor
            else:
                # If no, all pages have been fetched, so we break the loop.
                break

        if not all_properties:
            print("\n✅ Success! No properties were found for this agency.")
            return

        print("\n✅ Successfully fetched all properties across all pages!")
        print(f"Total properties found: {len(all_properties)}")
        print("-" * 50)

        # Print a summary of each property found
        print("Summary of all properties:")
        for prop in all_properties:
            print(f"  - UID: {prop.uid}, Name: {prop.name}")

        # For demonstration, print the full details of the first property
        if all_properties:
            print("\nFull details of the first property:")
            pprint.pprint(all_properties[0].model_dump())
            print("-" * 50)

    except HostfullyException as e:
        print(f"\n❌ An API error occurred: {e}")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")


if __name__ == "__main__":
    # --- IMPORTANT ---
    # Replace this with a REAL agency UID from your Hostfully account.

    SAMPLE_AGENCY_UID = os.getenv("AGENCY_UID")

    fetch_all_agency_properties(agency_uid=SAMPLE_AGENCY_UID)