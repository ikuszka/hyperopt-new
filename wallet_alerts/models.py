"""Közös adatszerkezetek."""

from __future__ import annotations

from dataclasses import dataclass


# Az EVM láncok CoinGecko "asset platform" azonosítója és Alchemy hálózati
# aldomainje. Innen állítjuk össze az API-hívásokat.
EVM_CHAINS: dict[str, dict[str, str]] = {
    "ethereum": {"coingecko": "ethereum", "alchemy": "eth-mainnet"},
    "polygon": {"coingecko": "polygon-pos", "alchemy": "polygon-mainnet"},
    "arbitrum": {"coingecko": "arbitrum-one", "alchemy": "arb-mainnet"},
    "base": {"coingecko": "base", "alchemy": "base-mainnet"},
    "optimism": {"coingecko": "optimistic-ethereum", "alchemy": "opt-mainnet"},
    "bsc": {"coingecko": "binance-smart-chain", "alchemy": "bnb-mainnet"},
}

SOLANA_CHAIN = "solana"
SOLANA_COINGECKO_PLATFORM = "solana"

SUPPORTED_CHAINS = set(EVM_CHAINS) | {SOLANA_CHAIN}


@dataclass(frozen=True)
class TokenHolding:
    """Egy wallet egy tokenjének egyenlege."""

    chain: str
    contract: str  # EVM kontraktcím (0x...) vagy Solana mint cím
    amount: float  # ember által olvasható mennyiség (decimals figyelembe véve)
    symbol: str | None = None

    @property
    def key(self) -> str:
        """Egyedi azonosító az ársorozat tárolásához."""
        return f"{self.chain}:{self.contract.lower()}"
