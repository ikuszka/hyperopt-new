"""Ársorozat és értesítési állapot perzisztálása JSON fájlban."""

from __future__ import annotations

import json
import logging
import os
import tempfile
from dataclasses import dataclass, field

log = logging.getLogger(__name__)


@dataclass
class TokenState:
    # (epoch_seconds, price_usd) minták időrendben
    samples: list[list[float]] = field(default_factory=list)
    last_alert_ts: float = 0.0
    symbol: str | None = None

    def add_sample(self, ts: float, price: float) -> None:
        self.samples.append([float(ts), float(price)])

    def prune(self, older_than_ts: float) -> None:
        """Eldobja az `older_than_ts`-nél régebbi mintákat, de legalább egyet
        megtart (a baseline visszafelé kereséshez)."""
        self.samples = [s for s in self.samples if s[0] >= older_than_ts] or self.samples[-1:]


class Store:
    """Egyszerű JSON-alapú állapottár, atomikus íráskezeléssel."""

    def __init__(self, path: str):
        self.path = path
        self.tokens: dict[str, TokenState] = {}
        self._load()

    def _load(self) -> None:
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
        except (json.JSONDecodeError, OSError) as exc:
            log.warning("Az állapotfájl nem olvasható (%s), újrakezdés: %s", self.path, exc)
            return
        for key, value in (raw.get("tokens") or {}).items():
            self.tokens[key] = TokenState(
                samples=[list(map(float, s)) for s in value.get("samples", [])],
                last_alert_ts=float(value.get("last_alert_ts", 0.0)),
                symbol=value.get("symbol"),
            )

    def get(self, key: str) -> TokenState:
        state = self.tokens.get(key)
        if state is None:
            state = TokenState()
            self.tokens[key] = state
        return state

    def save(self) -> None:
        directory = os.path.dirname(self.path) or "."
        os.makedirs(directory, exist_ok=True)
        serialised = {
            "tokens": {
                key: {
                    "samples": state.samples,
                    "last_alert_ts": state.last_alert_ts,
                    "symbol": state.symbol,
                }
                for key, state in self.tokens.items()
            }
        }
        fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(serialised, fh)
            os.replace(tmp, self.path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
