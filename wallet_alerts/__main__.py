"""CLI belépési pont: `python -m wallet_alerts`."""

from __future__ import annotations

import argparse
import logging
import sys

from .config import ConfigError, load_config, load_dotenv
from .monitor import run_loop, run_once
from .notifier import DiscordNotifier
from .storage import Store


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wallet_alerts",
        description="EVM/Solana wallet token árfigyelő Discord értesítéssel.",
    )
    parser.add_argument("--config", default="config.yaml", help="A config YAML útvonala.")
    parser.add_argument("--env", default=".env", help="A .env fájl útvonala.")
    parser.add_argument(
        "--state",
        default="data/price_history.json",
        help="Az ársorozat/állapot fájl útvonala.",
    )
    parser.add_argument("--loop", action="store_true", help="Folyamatos figyelés.")
    parser.add_argument(
        "--test-notify",
        action="store_true",
        help="Teszt értesítés küldése a Discord webhookra, majd kilépés.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    load_dotenv(args.env)

    try:
        cfg = load_config(args.config)
    except ConfigError as exc:
        print(f"Konfigurációs hiba: {exc}", file=sys.stderr)
        return 2

    if not cfg.discord_webhook_url:
        print(
            "Hiányzik a DISCORD_WEBHOOK_URL a .env-ből – értesítés nem küldhető.",
            file=sys.stderr,
        )
        return 2

    notifier = DiscordNotifier(cfg.discord_webhook_url, cfg.discord_username)

    if args.test_notify:
        ok = notifier.send_test()
        print("Teszt értesítés elküldve." if ok else "A teszt értesítés sikertelen.")
        return 0 if ok else 1

    store = Store(args.state)

    if args.loop:
        try:
            run_loop(cfg, store, notifier)
        except KeyboardInterrupt:
            print("Leállítva.")
        return 0

    sent = run_once(cfg, store, notifier)
    print(f"Ciklus kész. Kiküldött értesítések: {sent}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
