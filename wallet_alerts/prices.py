"""Token árak lekérése a CoinGecko-ról kontraktcím alapján.

A `simple/token_price/{platform}` végpont közvetlenül kontraktcímre ad USD
árat, így nem kell külön coin-id feloldás.
"""

from __future__ import annotations

import logging

import requests

from .models import EVM_CHAINS, SOLANA_CHAIN, SOLANA_COINGECKO_PLATFORM

log = logging.getLogger(__name__)

BASE_URL = "https://api.coingecko.com/api/v3"
TIMEOUT = 30
# A CoinGecko URL-hossza limitált; cím-kötegenként ennyit kérdezünk le.
BATCH_SIZE = 50


def _platform_for_chain(chain: str) -> str | None:
    if chain == SOLANA_CHAIN:
        return SOLANA_COINGECKO_PLATFORM
    info = EVM_CHAINS.get(chain)
    return info["coingecko"] if info else None


def _session_headers(api_key: str) -> dict:
    return {"x-cg-demo-api-key": api_key} if api_key else {}


def fetch_prices(
    chain: str, contracts: list[str], api_key: str = ""
) -> dict[str, float]:
    """Kontraktcím -> USD ár (kisbetűs címkulccsal). Hiányzó árak kimaradnak."""
    platform = _platform_for_chain(chain)
    if not platform or not contracts:
        return {}

    headers = _session_headers(api_key)
    prices: dict[str, float] = {}

    # duplikátumok kiszűrése, sorrend megtartása
    unique = list(dict.fromkeys(c.lower() for c in contracts))

    for start in range(0, len(unique), BATCH_SIZE):
        batch = unique[start : start + BATCH_SIZE]
        params = {
            "contract_addresses": ",".join(batch),
            "vs_currencies": "usd",
        }
        try:
            resp = requests.get(
                f"{BASE_URL}/simple/token_price/{platform}",
                params=params,
                headers=headers,
                timeout=TIMEOUT,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            log.warning("Ár lekérés sikertelen (%s): %s", platform, exc)
            continue

        for addr, payload in data.items():
            usd = payload.get("usd") if isinstance(payload, dict) else None
            if isinstance(usd, (int, float)):
                prices[addr.lower()] = float(usd)

    return prices
