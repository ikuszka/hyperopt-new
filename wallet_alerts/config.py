"""Konfiguráció betöltése és validálása."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

import yaml

from .models import SUPPORTED_CHAINS


class ConfigError(Exception):
    """Hibás vagy hiányos konfiguráció."""


@dataclass(frozen=True)
class WalletConfig:
    chain: str
    address: str
    label: str | None = None

    @property
    def display(self) -> str:
        return self.label or f"{self.chain}:{self.address[:6]}…{self.address[-4:]}"


@dataclass(frozen=True)
class Config:
    wallets: list[WalletConfig]
    poll_interval_seconds: int = 300
    window_minutes: int = 60
    threshold_percent: float = 20.0
    cooldown_minutes: int = 120
    min_usd_value: float = 25.0
    discord_username: str = "Wallet Token Price Alerts"

    # Környezeti változókból feloldott titkok
    discord_webhook_url: str = ""
    alchemy_api_key: str = ""
    solana_rpc_url: str = ""
    coingecko_api_key: str = ""

    extra: dict = field(default_factory=dict)


def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def load_config(path: str) -> Config:
    """Beolvassa a YAML configot és a környezeti változókat egy Config-ba."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh) or {}
    except FileNotFoundError as exc:
        raise ConfigError(f"A config fájl nem található: {path}") from exc
    except yaml.YAMLError as exc:
        raise ConfigError(f"Hibás YAML a config fájlban: {exc}") from exc

    if not isinstance(raw, dict):
        raise ConfigError("A config fájl gyökerének leképezésnek (kulcs: érték) kell lennie.")

    wallets_raw = raw.get("wallets")
    if not isinstance(wallets_raw, list) or not wallets_raw:
        raise ConfigError("Legalább egy wallet megadása kötelező a `wallets` listában.")

    wallets: list[WalletConfig] = []
    for i, item in enumerate(wallets_raw):
        if not isinstance(item, dict):
            raise ConfigError(f"A(z) {i}. wallet bejegyzésnek leképezésnek kell lennie.")
        chain = str(item.get("chain", "")).strip().lower()
        address = str(item.get("address", "")).strip()
        if chain not in SUPPORTED_CHAINS:
            raise ConfigError(
                f"A(z) {i}. wallet ismeretlen láncot ad meg: {chain!r}. "
                f"Támogatott: {', '.join(sorted(SUPPORTED_CHAINS))}."
            )
        if not address:
            raise ConfigError(f"A(z) {i}. wallethez ({chain}) hiányzik a cím.")
        label = item.get("label")
        wallets.append(WalletConfig(chain=chain, address=address, label=label))

    discord_raw = raw.get("discord") or {}
    if not isinstance(discord_raw, dict):
        raise ConfigError("A `discord` szekciónak leképezésnek kell lennie.")

    cfg = Config(
        wallets=wallets,
        poll_interval_seconds=int(raw.get("poll_interval_seconds", 300)),
        window_minutes=int(raw.get("window_minutes", 60)),
        threshold_percent=float(raw.get("threshold_percent", 20)),
        cooldown_minutes=int(raw.get("cooldown_minutes", 120)),
        min_usd_value=float(raw.get("min_usd_value", 25)),
        discord_username=str(discord_raw.get("username", "Wallet Token Price Alerts")),
        discord_webhook_url=_env("DISCORD_WEBHOOK_URL"),
        alchemy_api_key=_env("ALCHEMY_API_KEY"),
        solana_rpc_url=_env("SOLANA_RPC_URL"),
        coingecko_api_key=_env("COINGECKO_API_KEY"),
    )

    _validate_runtime(cfg)
    return cfg


def _validate_runtime(cfg: Config) -> None:
    if cfg.poll_interval_seconds < 10:
        raise ConfigError("A `poll_interval_seconds` legalább 10 legyen.")
    if cfg.window_minutes <= 0:
        raise ConfigError("A `window_minutes` pozitív legyen.")
    if cfg.threshold_percent <= 0:
        raise ConfigError("A `threshold_percent` pozitív legyen.")
    if cfg.cooldown_minutes < 0:
        raise ConfigError("A `cooldown_minutes` nem lehet negatív.")

    has_evm = any(w.chain != "solana" for w in cfg.wallets)
    if has_evm and not cfg.alchemy_api_key:
        raise ConfigError(
            "EVM walletek vannak megadva, de hiányzik az ALCHEMY_API_KEY a .env-ből."
        )


def load_dotenv(path: str = ".env") -> None:
    """Minimal .env betöltő – nincs külső függőség.

    Csak akkor állít be változót, ha az még nincs a környezetben, így a már
    beállított shell-változókat nem írja felül.
    """
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value
