"""
Fetch several properties concurrently with the async client.

    export HOSTFULLY_API_KEY=...  HOSTFULLY_SANDBOX_MODE=true  PROPERTY_UIDS=uid1,uid2,uid3
    python examples/async_properties.py
"""
import asyncio
from typing import List

from hostfully import AsyncClient, HostfullyException
from hostfully.models import PropertiesApi3ResponseDto

try:
    from _env import require_env
except ImportError:  # imported as examples._env by the tests
    from examples._env import require_env


async def run(client: AsyncClient, property_uids: List[str]) -> List[PropertiesApi3ResponseDto]:
    properties = await asyncio.gather(*(client.properties.aget(uid) for uid in property_uids))
    for prop in properties:
        print(f"{prop.uid}  {prop.name}")
    return list(properties)


async def amain() -> int:
    env = require_env("PROPERTY_UIDS")
    uids = [uid.strip() for uid in env["PROPERTY_UIDS"].split(",") if uid.strip()]
    try:
        async with AsyncClient() as client:
            await run(client, uids)
    except HostfullyException as e:
        print(f"Hostfully API error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(amain()))
