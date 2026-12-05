import os
import pprint
import json
from datetime import date, timedelta
from hostfully import Client, Settings
from hostfully.models.lead import LeadCreate, LeadUpdate
from hostfully.exceptions import HostfullyException, InvalidRequestError, AuthenticationError

def manage_lead_lifecycle():
    """
    Demonstrates a full lifecycle for managing a lead (booking inquiry):
    1. Create a new lead for a property.
    2. Retrieve the lead by its UID.
    3. Update the lead's status.
    4. List all leads for the property to see the change.
    5. Clean up by deleting the created lead.
    """
    # --- Step 1: Verify Configuration ---
    api_key = os.getenv("HOSTFULLY_API_KEY")
    is_sandbox = os.getenv("HOSTFULLY_SANDBOX_MODE", "false").lower() == "true"

    if not api_key:
        print("❌ Error: HOSTFULLY_API_KEY environment variable not set.")
        return

    if not is_sandbox:
        print("❌ Error: This script is for the sandbox environment.")
        print("Please set HOSTFULLY_SANDBOX_MODE=true in your environment.")
        return

    # --- Configuration ---
    # Replace with REAL UIDs from your Hostfully sandbox account
    AGENCY_UID = os.getenv("AGENCY_UID")
    PROPERTY_UID = os.getenv("PROPERTY_UID")

    print(f"--- Starting lead management lifecycle for property UID: {PROPERTY_UID} ---")

    settings = Settings(api_key=api_key, sandbox_mode=True)
    client = Client(settings=settings)
    new_lead_uid = None
    
    try:
        # --- Step 2: Create a New Lead ---
        print("\n--- Step 2: Creating a new lead ---")
        
        check_in = date.today() + timedelta(days=30)
        check_out = date.today() + timedelta(days=35)

        # Use camelCase field names to match the Pydantic model
        lead_payload = LeadCreate(
            agencyUid=AGENCY_UID,
            propertyUid=PROPERTY_UID,
            firstName="John",
            lastName="Doe",
            email="john.doe.example@example.com",
            checkInDate=check_in,
            checkOutDate=check_out,
            numberOfAdults=2,
            numberOfChildren=1
        )

        new_lead = client.leads.create(payload=lead_payload)
        new_lead_uid = new_lead.uid
        print("✅ Lead created successfully!")
        pprint.pprint(new_lead.model_dump())

        # --- Step 3: Retrieve the Created Lead ---
        print(f"\n--- Step 3: Retrieving lead {new_lead_uid} ---")
        retrieved_lead = client.leads.get(uid=new_lead_uid)
        print("✅ Lead retrieved successfully!")
        assert retrieved_lead.uid == new_lead_uid
        # The GET response nests guest details
        assert retrieved_lead.guest.firstName == "John"
        pprint.pprint(retrieved_lead.model_dump())

        # --- Step 4: Update the Lead's Status ---
        print(f"\n--- Step 4: Updating status for lead {new_lead_uid} ---")
        update_payload = LeadUpdate(status="INQUIRY")
        updated_lead = client.leads.update(uid=new_lead_uid, payload=update_payload)
        print("✅ Lead updated successfully!")
        assert updated_lead.status == "INQUIRY"
        pprint.pprint(updated_lead.model_dump())

        # --- Step 5: List Leads to Verify the Update ---
        print(f"\n--- Step 5: Listing all leads for property {PROPERTY_UID} ---")
        all_leads_response = client.leads.list(property_uid=PROPERTY_UID)
        print(f"Found {len(all_leads_response.data)} leads.")
        for lead in all_leads_response.data:
            if lead.uid == new_lead_uid:
                print("Found our updated lead in the list:")
                pprint.pprint(lead.model_dump())
                assert lead.status == "INQUIRY"

    except InvalidRequestError as e:
        print(f"\n❌ Invalid Request Error (400 Bad Request): {e}")
        if e.response:
            print("\n--- Server Response ---")
            try:
                pprint.pprint(e.response.json())
            except Exception:
                print(e.response.text)
    except AuthenticationError as e:
        print(f"\n❌ Authentication Error (403 Forbidden): {e}")
    except HostfullyException as e:
        print(f"\n❌ An API error occurred: {e}")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")

    finally:
        # --- Step 6: Cleanup ---
        if new_lead_uid:
            print(f"\n--- Step 6: Cleaning up by deleting lead {new_lead_uid} ---")
            try:
                client.leads.delete(uid=new_lead_uid)
                print(f"✅ Lead {new_lead_uid} deleted successfully.")
            except HostfullyException as e:
                print(f"❌ Failed to delete lead {new_lead_uid}: {e}")
        
        print("\n--- Lifecycle example complete ---")


if __name__ == "__main__":
    manage_lead_lifecycle()
