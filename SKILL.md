---
name: skr-price
description: Get Seeker (SKR) real-time price and quick technical analysis via CoinGecko.
---

# SKR Price Skill

## What it does
- Fetches **real-time-ish** SKR price data from CoinGecko
- Outputs key metrics (USD price, 24h change, market cap, volume)
- Computes lightweight analysis (trend, volatility, momentum)

## Usage

```bash
python3 scripts/skr_price.py
```

With JSON output:

```bash
python3 scripts/skr_price.py --json
```

Adjust lookback days for analysis:

```bash
python3 scripts/skr_price.py --days 7
```
