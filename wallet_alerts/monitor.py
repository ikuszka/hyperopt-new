"""A figyelés összefűzése: egyenlegek → árak → kiértékelés → értesítés."""

from __future__ import annotations

import logging
import time

import requests

from . import providers
from .alerts import evaluate
from .config import Config
from .models import TokenHolding
from .notifier import DiscordNotifier
from .prices import fetch_prices
from .storage import Store

log = logging.getLogger(__name__)


def _collect_holdings(cfg: Config) -> dict[str, list[tuple[str, TokenHolding]]]:
    """Lánc -> [(wallet_label, holding)] összegyűjtve az összes walletből."""
    by_chain: dict[str, list[tuple[str, TokenHolding]]] = {}
    for wallet in cfg.wallets:
        try:
            holdings = providers.fetch_holdings(wallet, cfg)
        except (requests.RequestException, Exception) as exc:  # noqa: BLE001
            log.error("Egyenleg lekérés sikertelen (%s): %s", wallet.display, exc)
            continue
        for holding in holdings:
            by_chain.setdefault(holding.chain, []).append((wallet.display, holding))
    return by_chain


def run_once(cfg: Config, store: Store, notifier: DiscordNotifier) -> int:
    """Egy teljes figyelési ciklus. A kiküldött értesítések számát adja vissza."""
    now = time.time()
    window_seconds = cfg.window_minutes * 60
    by_chain = _collect_holdings(cfg)

    alerts_sent = 0
    for chain, items in by_chain.items():
        contracts = [h.contract for _, h in items]
        prices = fetch_prices(chain, contracts, cfg.coingecko_api_key)

        for wallet_label, holding in items:
            price = prices.get(holding.contract.lower())
            if price is None or price <= 0:
                continue

            holding_usd = holding.amount * price
            if holding_usd < cfg.min_usd_value:
                continue

            state = store.get(holding.key)
            if holding.symbol:
                state.symbol = holding.symbol
            state.add_sample(now, price)

            decision = evaluate(
                state,
                current_price=price,
                now=now,
                window_minutes=cfg.window_minutes,
                threshold_percent=cfg.threshold_percent,
                cooldown_minutes=cfg.cooldown_minutes,
            )

            if decision.triggered:
                sent = notifier.send_alert(
                    wallet_label=wallet_label,
                    chain=chain,
                    symbol=state.symbol,
                    contract=holding.contract,
                    current_price=price,
                    change_percent=decision.change_percent,
                    window_minutes=cfg.window_minutes,
                    holding_amount=holding.amount,
                    holding_usd=holding_usd,
                )
                if sent:
                    state.last_alert_ts = now
                    alerts_sent += 1
                    log.info(
                        "ÉRTESÍTÉS: %s %s +%.1f%%",
                        chain,
                        state.symbol or holding.contract,
                        decision.change_percent,
                    )

            # Régi minták metszése a fájl méretének kordában tartásához.
            # 2× ablakot tartunk meg, hogy a baseline biztosan elérhető legyen.
            state.prune(now - 2 * window_seconds)

    store.save()
    return alerts_sent


def run_loop(cfg: Config, store: Store, notifier: DiscordNotifier) -> None:
    log.info(
        "Figyelés indul: %d wallet, %ds-enként, ablak=%dp, küszöb=+%.1f%%",
        len(cfg.wallets),
        cfg.poll_interval_seconds,
        cfg.window_minutes,
        cfg.threshold_percent,
    )
    while True:
        try:
            run_once(cfg, store, notifier)
        except Exception as exc:  # noqa: BLE001 – a loop ne álljon le egy hibától
            log.exception("Ciklus hiba: %s", exc)
        time.sleep(cfg.poll_interval_seconds)
