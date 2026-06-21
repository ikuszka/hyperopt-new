"""A konfiguráció betöltésének tesztjei."""

from __future__ import annotations

import pytest

from wallet_alerts.config import ConfigError, load_config

VALID = """
poll_interval_seconds: 120
window_minutes: 30
threshold_percent: 25
wallets:
  - chain: ethereum
    address: "0x1234"
    label: "main"
  - chain: solana
    address: "Abc123"
discord:
  username: "Bot"
"""


def _write(tmp_path, text):
    p = tmp_path / "config.yaml"
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_load_valid(tmp_path, monkeypatch):
    monkeypatch.setenv("ALCHEMY_API_KEY", "key")
    cfg = load_config(_write(tmp_path, VALID))
    assert cfg.threshold_percent == 25
    assert len(cfg.wallets) == 2
    assert cfg.wallets[0].label == "main"
    assert cfg.discord_username == "Bot"


def test_missing_file(tmp_path):
    with pytest.raises(ConfigError):
        load_config(str(tmp_path / "missing.yaml"))


def test_unknown_chain(tmp_path):
    text = """
wallets:
  - chain: dogechain
    address: "0x1"
"""
    with pytest.raises(ConfigError, match="ismeretlen láncot"):
        load_config(_write(tmp_path, text))


def test_no_wallets(tmp_path):
    with pytest.raises(ConfigError, match="Legalább egy wallet"):
        load_config(_write(tmp_path, "wallets: []\n"))


def test_evm_requires_alchemy_key(tmp_path, monkeypatch):
    monkeypatch.delenv("ALCHEMY_API_KEY", raising=False)
    text = """
wallets:
  - chain: ethereum
    address: "0x1"
"""
    with pytest.raises(ConfigError, match="ALCHEMY_API_KEY"):
        load_config(_write(tmp_path, text))


def test_solana_only_no_alchemy_needed(tmp_path, monkeypatch):
    monkeypatch.delenv("ALCHEMY_API_KEY", raising=False)
    text = """
wallets:
  - chain: solana
    address: "Abc"
"""
    cfg = load_config(_write(tmp_path, text))
    assert len(cfg.wallets) == 1
