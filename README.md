# Wallet Token Price Alerts

Figyeli a megadott **EVM** (Ethereum, Polygon, Arbitrum, Base, Optimism, BSC) és
**Solana** walletekben lévő tokeneket, és ha valamelyik token piaci ára egy
beállítható időablakon belül **radikálisan megnő** (pl. +20% egy órán belül),
**Discord** értesítést küld webhookon keresztül.

## Hogyan működik

1. Lekéri a walletekben lévő nem-nulla token-egyenlegeket
   (EVM: Alchemy, Solana: RPC `getTokenAccountsByOwner`).
2. Lekéri a tokenek aktuális USD árát kontraktcím alapján (CoinGecko).
3. Minden tokenhez ársorozatot tárol (`data/price_history.json`).
4. Ha az aktuális ár a beállított időablakon belül a `threshold_percent`
   küszöbnél nagyobb mértékben nőtt, Discord értesítést küld.
5. A `cooldown_minutes` megakadályozza, hogy ugyanarról a tokenről percenként
   spammeljen.

A 2–5. lépés `poll_interval_seconds`-enként ismétlődik (folyamatos `--loop`
módban), vagy egyszer fut le cron alól.

## Telepítés

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Konfiguráció

1. Másold le a példa fájlokat:

   ```bash
   cp config.example.yaml config.yaml
   cp .env.example .env
   ```

2. Töltsd ki a `.env`-et a kulcsokkal:

   | Változó | Kötelező | Leírás |
   | --- | --- | --- |
   | `DISCORD_WEBHOOK_URL` | igen | Discord csatorna webhook URL-je |
   | `ALCHEMY_API_KEY` | EVM walletekhez | Alchemy API kulcs (ingyenes tier elég) |
   | `SOLANA_RPC_URL` | Solana walletekhez | Solana RPC végpont (pl. Helius URL); alapértelmezett a publikus mainnet |
   | `COINGECKO_API_KEY` | nem | CoinGecko Demo/Pro kulcs a magasabb rate limithez |

3. Írd be a walletjeidet és a küszöböket a `config.yaml`-ba.

### Discord webhook létrehozása

Discord szerver → **Beállítások** → **Integrations** → **Webhooks** →
**New Webhook** → másold a **Webhook URL**-t a `.env`-be.

## Futtatás

Egyszeri lefutás (cronhoz ideális):

```bash
python -m wallet_alerts --config config.yaml
```

Folyamatos figyelés:

```bash
python -m wallet_alerts --config config.yaml --loop
```

Teszt értesítés (ellenőrzi a Discord webhookot):

```bash
python -m wallet_alerts --config config.yaml --test-notify
```

### Cron példa (5 percenként)

```cron
*/5 * * * * cd /path/to/project && /path/to/.venv/bin/python -m wallet_alerts --config config.yaml >> cron.log 2>&1
```

## Tesztek

```bash
pip install -r requirements-dev.txt
pytest
```

## Megjegyzések / korlátok

- A token-felfedezés a wallet *aktuális* egyenlegeire épül: ha egy token
  egyenlege nulla, nem figyeli.
- Az árak forrása a CoinGecko; csak az ott listázott (és kontacktcím alapján
  feloldható) tokenek áráról kapunk adatot.
- A `min_usd_value` szűrővel kihagyhatók a "dust" (értéktelen) tokenek.
- A backend providerek (Alchemy/CoinGecko) rate limitelnek; állítsd a
  `poll_interval_seconds`-t ésszerűen (>= 60s ajánlott).
