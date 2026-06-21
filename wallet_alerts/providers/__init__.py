"""Wallet egyenleg-lekérdező providerek."""

from __future__ import annotations

import logging

from ..config import Config, WalletConfig
from ..models import SOLANA_CHAIN, TokenHolding
from . import evm, solana

log = logging.getLogger(__name__)


def fetch_holdings(wallet: WalletConfig, cfg: Config) -> list[TokenHolding]:
    """Lekéri egy wallet nem-nulla token-egyenlegeit a megfelelő providerrel."""
    if wallet.chain == SOLANA_CHAIN:
        return solana.fetch_holdings(wallet.address, cfg.solana_rpc_url)
    return evm.fetch_holdings(wallet.chain, wallet.address, cfg.alchemy_api_key)
