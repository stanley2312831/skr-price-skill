#!/usr/bin/env python3
import argparse
import json
import math
import statistics
import sys
import urllib.parse
import urllib.request

BASE = "https://api.coingecko.com/api/v3"


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "skr-price-skill/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def resolve_skr_coin_id():
    q = urllib.parse.quote("skr")
    data = fetch_json(f"{BASE}/search?query={q}")
    coins = data.get("coins", [])
    # Prefer exact symbol match
    exact = [c for c in coins if (c.get("symbol") or "").lower() == "skr"]
    if exact:
        return exact[0]["id"], exact[0].get("name", "Unknown"), exact[0].get("symbol", "SKR")
    if coins:
        c = coins[0]
        return c["id"], c.get("name", "Unknown"), c.get("symbol", "SKR")
    raise RuntimeError("Could not resolve SKR coin id from CoinGecko search")


def get_market_snapshot(coin_id: str):
    ids = urllib.parse.quote(coin_id)
    url = (
        f"{BASE}/coins/markets?vs_currency=usd&ids={ids}"
        "&price_change_percentage=24h"
    )
    data = fetch_json(url)
    if not data:
        raise RuntimeError("No market data returned")
    return data[0]


def get_chart(coin_id: str, days: int):
    ids = urllib.parse.quote(coin_id)
    url = f"{BASE}/coins/{ids}/market_chart?vs_currency=usd&days={days}"
    data = fetch_json(url)
    prices = data.get("prices", [])
    if len(prices) < 20:
        raise RuntimeError("Not enough historical data for analysis")
    return prices


def pct(a, b):
    if a == 0:
        return 0.0
    return (b - a) / a * 100


def analyze(prices):
    series = [p[1] for p in prices]
    n = len(series)

    # Moving averages
    sma_short_n = max(5, n // 20)
    sma_long_n = max(20, n // 5)
    sma_short = sum(series[-sma_short_n:]) / sma_short_n
    sma_long = sum(series[-sma_long_n:]) / sma_long_n

    trend = "bullish" if sma_short > sma_long else "bearish" if sma_short < sma_long else "sideways"

    # Momentum (last 10% window)
    k = max(3, n // 10)
    momentum = pct(series[-k], series[-1])

    # Volatility of log returns
    returns = []
    for i in range(1, n):
        if series[i - 1] > 0 and series[i] > 0:
            returns.append(math.log(series[i] / series[i - 1]))
    vol = statistics.pstdev(returns) * 100 if returns else 0.0

    return {
        "trend": trend,
        "sma_short": sma_short,
        "sma_long": sma_long,
        "momentum_pct": momentum,
        "volatility_score": vol,
    }


def format_report(name, symbol, snap, ana):
    p = snap.get("current_price")
    ch24 = snap.get("price_change_percentage_24h")
    mcap = snap.get("market_cap")
    vol = snap.get("total_volume")

    lines = [
        f"{name} ({symbol.upper()})",
        f"Price (USD): ${p:,.8f}" if isinstance(p, (int, float)) else f"Price (USD): {p}",
        f"24h change: {ch24:+.2f}%" if isinstance(ch24, (int, float)) else f"24h change: {ch24}",
        f"Market cap: ${mcap:,.0f}" if isinstance(mcap, (int, float)) else f"Market cap: {mcap}",
        f"24h volume: ${vol:,.0f}" if isinstance(vol, (int, float)) else f"24h volume: {vol}",
        "",
        "Quick analysis:",
        f"- Trend: {ana['trend']} (short MA {ana['sma_short']:.8f} vs long MA {ana['sma_long']:.8f})",
        f"- Momentum: {ana['momentum_pct']:+.2f}% (recent window)",
        f"- Volatility score: {ana['volatility_score']:.4f}",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Get SKR real-time price + quick analysis")
    ap.add_argument("--days", type=int, default=7, help="Lookback days for analysis (default: 7)")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    coin_id, name, symbol = resolve_skr_coin_id()
    snap = get_market_snapshot(coin_id)
    prices = get_chart(coin_id, args.days)
    ana = analyze(prices)

    payload = {
        "coin_id": coin_id,
        "name": name,
        "symbol": symbol,
        "snapshot": {
            "current_price": snap.get("current_price"),
            "price_change_percentage_24h": snap.get("price_change_percentage_24h"),
            "market_cap": snap.get("market_cap"),
            "total_volume": snap.get("total_volume"),
        },
        "analysis": ana,
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_report(name, symbol, snap, ana))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
