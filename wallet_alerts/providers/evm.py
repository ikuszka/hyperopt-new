"""EVM token egyenlegek lekérése Alchemy-n keresztül.

Az `alchemy_getTokenBalances` adja a nem-nulla ERC-20 egyenlegeket, az
`alchemy_getTokenMetadata` pedig a decimals/symbol értékeket az olvasható
mennyiség és az USD-érték kiszámításához.
"""

from __future__ import annotations

import logging

import requests

from ..models import EVM_CHAINS, TokenHolding

log = logging.getLogger(__name__)

TIMEOUT = 30


class ProviderError(Exception):
    pass


def _rpc(url: str, method: str, params: list) -> dict:
    payload = {"id": 1, "jsonrpc": "2.0", "method": method, "params": params}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise ProviderError(f"{method} hiba: {data['error']}")
    return data.get("result", {})


def fetch_holdings(chain: str, address: str, api_key: str) -> list[TokenHolding]:
    if chain not in EVM_CHAINS:
        raise ProviderError(f"Nem támogatott EVM lánc: {chain}")
    if not api_key:
        raise ProviderError("Hiányzik az ALCHEMY_API_KEY.")

    network = EVM_CHAINS[chain]["alchemy"]
    url = f"https://{network}.g.alchemy.com/v2/{api_key}"

    result = _rpc(url, "alchemy_getTokenBalances", [address, "erc20"])
    balances = result.get("tokenBalances", [])

    holdings: list[TokenHolding] = []
    for entry in balances:
        raw_balance = entry.get("tokenBalance")
        contract = entry.get("contractAddress")
        if not contract or not raw_balance:
            continue
        try:
            raw_int = int(raw_balance, 16)
        except (ValueError, TypeError):
            continue
        if raw_int == 0:
            continue

        meta = _token_metadata(url, contract)
        decimals = meta.get("decimals")
        if decimals is None:
            # decimals nélkül nem tudunk olvasható mennyiséget számolni
            continue
        amount = raw_int / (10 ** int(decimals))
        holdings.append(
            TokenHolding(
                chain=chain,
                contract=contract,
                amount=amount,
                symbol=meta.get("symbol"),
            )
        )

    log.info("%s %s: %d token holding", chain, address, len(holdings))
    return holdings


def _token_metadata(url: str, contract: str) -> dict:
    try:
        return _rpc(url, "alchemy_getTokenMetadata", [contract]) or {}
    except (requests.RequestException, ProviderError) as exc:
        log.warning("Metadata lekérés sikertelen (%s): %s", contract, exc)
        return {}
