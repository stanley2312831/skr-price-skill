# SKR Price Skill

A practical OpenClaw skill to fetch **Seeker (SKR)** real-time price and generate a compact market analysis.

## Features

- Real-time-ish SKR snapshot from CoinGecko
- 24h price change, market cap, and volume
- Lightweight analysis:
  - Trend (short MA vs long MA)
  - Momentum (recent window)
  - Volatility score (log-return std dev)
- Supports plain text and JSON output

## Project Structure

```text
skr-price-skill/
├── SKILL.md
├── README.md
└── scripts/
    └── skr_price.py
```

## Usage

### Human-readable output

```bash
python3 scripts/skr_price.py
```

### JSON output

```bash
python3 scripts/skr_price.py --json
```

### Custom analysis lookback

```bash
python3 scripts/skr_price.py --days 14
```

## Example Output

```text
Seeker (SKR)
Price (USD): $0.12345678
24h change: +3.21%
Market cap: $12,345,678
24h volume: $1,234,567

Quick analysis:
- Trend: bullish (short MA 0.12000000 vs long MA 0.11000000)
- Momentum: +2.34% (recent window)
- Volatility score: 0.8123
```

## Data Source

- CoinGecko public API (`/search`, `/coins/markets`, `/market_chart`)

## Notes

- API has public rate limits; if hit, retry after a short pause.
- This is educational/monitoring tooling, not financial advice.

## Install as an OpenClaw local skill

Copy this folder into your OpenClaw skills directory:

```bash
cp -r skr-price-skill ~/.openclaw/workspace/skills/skr-price
```

Then run:

```bash
python3 ~/.openclaw/workspace/skills/skr-price/scripts/skr_price.py
```

---
Built for quick token monitoring workflows.
