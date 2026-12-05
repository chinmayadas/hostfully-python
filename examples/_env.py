"""Small helper shared by the examples: read required environment variables."""
import os
import sys
from typing import Dict


def require_env(*names: str) -> Dict[str, str]:
    """
    Returns the given environment variables, or exits with a helpful message
    if any is missing. HOSTFULLY_API_KEY is read by the client itself.
    """
    missing = [name for name in ("HOSTFULLY_API_KEY",) + names if not os.getenv(name)]
    if missing:
        print(f"Set these environment variables first: {', '.join(missing)}", file=sys.stderr)
        print("Tip: export HOSTFULLY_SANDBOX_MODE=true to run against the sandbox.", file=sys.stderr)
        sys.exit(2)
    return {name: os.environ[name] for name in names}
