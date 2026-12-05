import os
import pprint
from hostfully import Client
from hostfully.exceptions import (
    HostfullyException,
    AuthenticationError,
    InvalidRequestError,
)

def fetch_property_details(property_uid: str):
    """
    Initializes the Hostfully client, fetches details for a specific
    property, and prints the result.

    Args:
        property_uid: The unique identifier (UID) of the property to fetch.
    """
    print(f"Attempting to fetch details for property UID: {property_uid}...")

    # 1. Check if the API key is set in the environment
    if not os.getenv("HOSTFULLY_API_KEY"):
        print("Error: HOSTFULLY_API_KEY environment variable not set.")
        print("Please set it before running the script.")
        return

    try:
        # 2. Initialize the synchronous client
        # The client automatically reads configuration from environment variables.
        client = Client()

        # 3. Access the 'properties' endpoint and call the 'get' method.
        # This method corresponds to GET /api/v3.2/properties/{uid}
        property_details = client.properties.get(uid=property_uid)

        # 4. Print the results for verification.
        # The result is a Pydantic model, which can be easily converted to a
        # dictionary for clean printing.
        print("\n✅ Successfully fetched property details!")
        print("-" * 40)
        pprint.pprint(property_details.model_dump())
        print("-" * 40)

    except AuthenticationError as e:
        print(f"\n❌ Error: Authentication failed. Please check your API key.\n{e}")
    except InvalidRequestError as e:
        print(f"\n❌ Error: Invalid request. The API returned an error: {e}")
        print("This could mean the property UID is incorrect or was not found.")
    except HostfullyException as e:
        # Catch any other specific Hostfully API errors
        print(f"\n❌ An API error occurred: {e}")
    except Exception as e:
        # Catch any other unexpected errors (e.g., network issues)
        print(f"\n❌ An unexpected error occurred: {e}")



if __name__ == "__main__":
    # --- IMPORTANT ---
    '''
    Step 1: 

    Installation: Make sure you have installed the library and its dependencies in your virtual environment:
    pip install -e '.[test]'

    Step 2:
    You must set your Hostfully API key as an environment variable. 
    The client is configured to read it from HOSTFULLY_API_KEY

    On macOS/Linux: export HOSTFULLY_API_KEY="your_actual_api_key_here"
    On Windows (Command Prompt): set HOSTFULLY_API_KEY="your_actual_api_key_here"
    On Windows (PowerShell): $env:HOSTFULLY_API_KEY="your_actual_api_key_here"

    Step 3:

    Set the HOSTFULLY_SANDBOX_MODE environment variable to true to use the sandbox URL. 
    If the variable is not set or is set to false, the client will default to the production URL.

    To use the Sandbox URL:

    On macOS/Linux: export HOSTFULLY_SANDBOX_MODE=true
    On Windows (Command Prompt): set HOSTFULLY_SANDBOX_MODE=true
    On Windows (PowerShell): $env:HOSTFULLY_SANDBOX_MODE=true

    To use the Production URL (Default):

    Simply unset the variable or set it to false.

    On macOS/Linux: unset HOSTFULLY_SANDBOX_MODE
    On Windows (Command Prompt): unset HOSTFULLY_SANDBOX_MODE

    '''
    # Replace this with a REAL property UID from your Hostfully account.
    # Using a fake UID will result in an InvalidRequestError (404 Not Found).
    SAMPLE_PROPERTY_UID = os.getenv("PROPERTY_UID")

    fetch_property_details(property_uid=SAMPLE_PROPERTY_UID)
