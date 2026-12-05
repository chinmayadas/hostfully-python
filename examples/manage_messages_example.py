import os
import pprint
from hostfully import Client, Settings
from hostfully.models.message import MessageCreate
from hostfully.exceptions import HostfullyException, InvalidRequestError

def manage_message_threads():
    """
    A full example demonstrating how to interact with the message threads
    and messages endpoints.

    Workflow:
    1. List all message threads for a given agency.
    2. If threads exist, select the first one.
    3. List all messages within that selected thread.
    4. Post a new message (a reply) to that thread.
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
    # Replace this with a REAL agency UID from your Hostfully account
    AGENCY_UID = os.getenv("AGENCY_UID")

    print(f"--- Starting message management for agency UID: {AGENCY_UID} ---")

    try:
        settings = Settings(api_key=api_key, sandbox_mode=True)
        client = Client(settings=settings)

        # --- Step 2: List all message threads for the agency ---
        print("\n--- Step 2: Fetching all message threads ---")
        threads_response = client.threads.list(agency_uid=AGENCY_UID)

        if not threads_response.data:
            print("No message threads found for this agency.")
            return

        print(f"Found {len(threads_response.data)} threads.")
        
        # Select the first thread for this example
        first_thread = threads_response.data[0]
        thread_uid = first_thread.uid
        print(f"Selected first thread for details (UID: {thread_uid})")
        print("-" * 50)

        # --- Step 3: List all messages within the selected thread ---
        print(f"\n--- Step 3: Fetching messages for thread {thread_uid} ---")
        messages_response = client.messages.list(thread_uid=thread_uid)

        if not messages_response.data:
            print("No messages found in this thread.")
        else:
            print(f"Found {len(messages_response.data)} messages:")
            for message in messages_response.data:
                print(f"  - From: {message.from_} ({message.sender_type}) at {message.created_at}")
                print(f"    Body: {message.body}")
        
        print("-" * 50)

        # --- Step 4: Post a new message (reply) to the thread ---
        print(f"\n--- Step 4: Sending a reply to thread {thread_uid} ---")
        reply_payload = MessageCreate(
            threadUid=thread_uid,
            body="This is an automated reply sent from the Python SDK."
        )
        
        new_message = client.messages.create(payload=reply_payload)

        print("✅ Reply sent successfully!")
        pprint.pprint(new_message.model_dump())
        print("-" * 50)

    except InvalidRequestError as e:
        print(f"\n❌ Invalid Request Error (400 Bad Request): {e}")
        if e.response:
            print("\n--- Server Response ---")
            try:
                pprint.pprint(e.response.json())
            except Exception:
                print(e.response.text)
            print("-----------------------")
    except HostfullyException as e:
        print(f"\n❌ An API error occurred: {e}")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")

if __name__ == "__main__":
    manage_message_threads()
