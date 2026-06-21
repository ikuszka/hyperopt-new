"""Discord webhook értesítések."""

from __future__ import annotations

import logging

import requests

log = logging.getLogger(__name__)

TIMEOUT = 30

# CoinGecko/Explorer link a tokenhez (informatív, kattintható)
_EXPLORER = {
    "ethereum": "https://etherscan.io/token/{c}",
    "polygon": "https://polygonscan.com/token/{c}",
    "arbitrum": "https://arbiscan.io/token/{c}",
    "base": "https://basescan.org/token/{c}",
    "optimism": "https://optimistic.etherscan.io/token/{c}",
    "bsc": "https://bscscan.com/token/{c}",
    "solana": "https://solscan.io/token/{c}",
}


class DiscordNotifier:
    def __init__(self, webhook_url: str, username: str = "Wallet Token Price Alerts"):
        self.webhook_url = webhook_url
        self.username = username

    def _post(self, payload: dict) -> bool:
        if not self.webhook_url:
            log.error("Nincs Discord webhook URL beállítva.")
            return False
        try:
            resp = requests.post(self.webhook_url, json=payload, timeout=TIMEOUT)
            resp.raise_for_status()
            return True
        except requests.RequestException as exc:
            log.error("Discord értesítés sikertelen: %s", exc)
            return False

    def send_test(self) -> bool:
        return self._post(
            {
                "username": self.username,
                "content": "✅ Wallet Token Price Alerts teszt – a webhook működik!",
            }
        )

    def send_alert(
        self,
        *,
        wallet_label: str,
        chain: str,
        symbol: str | None,
        contract: str,
        current_price: float,
        change_percent: float,
        window_minutes: float,
        holding_amount: float,
        holding_usd: float,
    ) -> bool:
        name = symbol or contract[:10]
        url = _EXPLORER.get(chain, "{c}").format(c=contract)
        embed = {
            "title": f"🚀 {name} +{change_percent:.1f}% ({chain})",
            "url": url if url.startswith("http") else None,
            "color": 0x2ECC71,
            "fields": [
                {"name": "Wallet", "value": wallet_label, "inline": True},
                {"name": "Lánc", "value": chain, "inline": True},
                {
                    "name": f"Változás (~{window_minutes:.0f} perc)",
                    "value": f"+{change_percent:.2f}%",
                    "inline": True,
                },
                {"name": "Aktuális ár", "value": f"${current_price:,.6f}", "inline": True},
                {
                    "name": "Egyenleg",
                    "value": f"{holding_amount:,.4f} {symbol or ''}".strip(),
                    "inline": True,
                },
                {"name": "Holding érték", "value": f"${holding_usd:,.2f}", "inline": True},
                {"name": "Kontrakt", "value": f"`{contract}`", "inline": False},
            ],
        }
        # None url mező eltávolítása (Discord elutasítja)
        if not embed["url"]:
            embed.pop("url")
        return self._post({"username": self.username, "embeds": [embed]})
