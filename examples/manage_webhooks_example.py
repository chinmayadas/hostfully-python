import os
import pprint
from hostfully import Client
from hostfully.models.webhook import WebhookCreate
from hostfully.exceptions import HostfullyException, InvalidRequestError

def manage_webhooks_lifecycle():
    """
    A full example demonstrating how to register different types of webhooks
    using the corrected payload logic based on the event type.
    """
    if not os.getenv("HOSTFULLY_API_KEY"):
        print("Error: HOSTFULLY_API_KEY environment variable not set.")
        return

    # --- Configuration ---
    # Replace these with REAL UIDs from your Hostfully account
    SAMPLE_AGENCY_UID = os.getenv("AGENCY_UID")
    SAMPLE_PROPERTY_UID = os.getenv("PROPERTY_UID")
    
    client = Client()
    created_webhook_uids = []

    try:
        # ======================================================================
        # STEP 1: List all currently registered webhooks to avoid duplicates
        # ======================================================================
        print("--- STEP 1: Fetching all existing webhooks ---")
        existing_webhooks = []
        current_cursor = None
        while True:
            # Pass the agency_uid to the list method to scope the request.
            response = client.webhooks.list(
                agency_uid=SAMPLE_AGENCY_UID,
                starting_after=current_cursor
            )
            if response.data:
                existing_webhooks.extend(response.data)
            if not response.pagination.has_next_page:
                break
            current_cursor = response.pagination.end_cursor
        
        print(f"Found {len(existing_webhooks)} existing webhooks.")
        # --- DEBUGGING STEP ---
        # Print the full details of the existing webhooks
        print("--- Details of Existing Webhooks ---")
        pprint.pprint([wh.model_dump() for wh in existing_webhooks])
        print("-" * 50)

        # ======================================================================
        # EXAMPLE 1: Register an Agency-Level Webhook (for NEW_BOOKING)
        # ======================================================================
        print("\n--- EXAMPLE 1: Attempting to register agency-level webhook for NEW_BOOKING ---")
        
        agency_payload = WebhookCreate(
            webhook_type="POST_JSON",
            event_type="NEW_BOOKING",
            callback_url="CALLBACK_URL_HERE",
            # FIX: For agency-level events, the API expects the agency's UID in BOTH
            # the agency_uid and object_uid fields.
            agency_uid=SAMPLE_AGENCY_UID,
            object_uid=SAMPLE_AGENCY_UID
        )
        
        # Check if this webhook already exists
        agency_webhook_exists = any(
            wh.callback_url == agency_payload.callback_url and wh.event_type == agency_payload.event_type
            for wh in existing_webhooks
        )

        if agency_webhook_exists:
            print("SKIPPED: An agency-level webhook for NEW_BOOKING with this URL already exists.")
        else:
            agency_webhook = client.webhooks.create(payload=agency_payload)
            created_webhook_uids.append(agency_webhook.uid)
            print("✅ Agency-level webhook registered successfully!")
            pprint.pprint(agency_webhook.model_dump())
        
        print("-" * 50)

        # ======================================================================
        # EXAMPLE 2: Register a Property-Level Webhook (for PINCODE_CREATED)
        # ======================================================================
        print("\n--- EXAMPLE 2: Attempting to register property-level webhook for PINCODE_CREATED ---")

        property_payload = WebhookCreate(
            webhook_type="POST_JSON",
            event_type="PINCODE_CREATED",
            callback_url="CALLBACK_URL_HERE",
            # For property-level events, agency_uid provides context and
            # object_uid specifies the property.
            agency_uid=SAMPLE_AGENCY_UID,
            object_uid=SAMPLE_PROPERTY_UID
        )

        # Check if this webhook already exists
        property_webhook_exists = any(
            wh.callback_url == property_payload.callback_url and wh.event_type == property_payload.event_type
            for wh in existing_webhooks
        )

        if property_webhook_exists:
            print("SKIPPED: A property-level webhook for PINCODE_CREATED with this URL already exists.")
        else:
            property_webhook = client.webhooks.create(payload=property_payload)
            created_webhook_uids.append(property_webhook.uid)
            print("✅ Property-level webhook registered successfully!")
            pprint.pprint(property_webhook.model_dump())

        print("-" * 50)

    except InvalidRequestError as e:
        print(f"\n❌ Invalid Request Error: {e}")
        print("This could be due to an invalid payload or endpoint issue.")
    except HostfullyException as e:
        print(f"\n❌ An API error occurred during the process: {e}")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")

    finally:
        # ======================================================================
        # STEP 3: Cleanup - Delete only the webhooks created during this run
        # ======================================================================
        if created_webhook_uids:
            print(f"\n--- Cleaning up by deleting {len(created_webhook_uids)} newly created webhooks ---")
            for uid in created_webhook_uids:
                try:
                    client.webhooks.delete(uid=uid)
                    print(f"✅ Webhook {uid} deleted successfully.")
                except HostfullyException as e:
                    print(f"❌ Failed to delete webhook {uid}: {e}")

if __name__ == "__main__":
    manage_webhooks_lifecycle()
