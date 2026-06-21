"""Solana SPL token egyenlegek lekérése standard RPC-vel.

A `getTokenAccountsByOwner` jsonParsed kódolással egy hívásban visszaadja a
mint címet, a mennyiséget és a decimals értéket.
"""

from __future__ import annotations

import logging

import requests

from ..models import SOLANA_CHAIN, TokenHolding

log = logging.getLogger(__name__)

TIMEOUT = 30
DEFAULT_RPC_URL = "https://api.mainnet-beta.solana.com"
TOKEN_PROGRAM_ID = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"


class ProviderError(Exception):
    pass


def fetch_holdings(address: str, rpc_url: str = "") -> list[TokenHolding]:
    url = rpc_url or DEFAULT_RPC_URL
    payload = {
        "id": 1,
        "jsonrpc": "2.0",
        "method": "getTokenAccountsByOwner",
        "params": [
            address,
            {"programId": TOKEN_PROGRAM_ID},
            {"encoding": "jsonParsed"},
        ],
    }
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise ProviderError(f"getTokenAccountsByOwner hiba: {data['error']}")

    accounts = (data.get("result") or {}).get("value", [])
    holdings: list[TokenHolding] = []
    for acc in accounts:
        try:
            info = acc["account"]["data"]["parsed"]["info"]
            mint = info["mint"]
            token_amount = info["tokenAmount"]
            amount = float(token_amount.get("uiAmount") or 0.0)
        except (KeyError, TypeError, ValueError):
            continue
        if amount <= 0:
            continue
        holdings.append(TokenHolding(chain=SOLANA_CHAIN, contract=mint, amount=amount))

    log.info("solana %s: %d token holding", address, len(holdings))
    return holdings
