"""Infinihash KYT Python SDK (alpha).

Thin requests wrapper around https://kyt.infinihash.com/api/v1. Designed to be
boring on purpose: every call returns the raw JSON the server sent back, and
errors surface as exceptions you can catch.

Quick start:

    from infinihash_kyt import Client  # alias of KYT
    client = Client(api_key="kyt_...")
    result = client.screen.address(
        "0x098B716B8Aaf21512996dC57EB0615e2383E2f96",
        chain="ethereum",
    )
    print(result["risk_score"], result["risk_level"])

Set the env var INFINIHASH_KYT_KEY if you prefer not to pass api_key explicitly.
"""

from .client import Client, KYT, KYTError

__all__ = ["Client", "KYT", "KYTError"]
__version__ = "0.2.3"
