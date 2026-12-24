#!/usr/bin/env python3
"""
抓取美股近 180 日日線 OHLCV（Yahoo Finance public chart API）
輸出至 data/quotes.json，供 GitHub Pages PWA 前端讀取。
單檔失敗會記錄錯誤並跳過，不中斷整批更新。
"""

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

# 預設追蹤清單（與 index.html 分類一致）
DEFAULT_TICKERS = {
    # 核心半導體
    "NVDA": "NVIDIA",
    "TSM": "台積電 ADR",
    "AVGO": "Broadcom",
    "MU": "Micron",
    "AMD": "AMD",
    # 低軌衛星
    "MDA": "MDA Space",
    "ECHO": "EchoStar",
    "ASTS": "AST SpaceMobile",
    "RKLB": "Rocket Lab",
    "GSAT": "Globalstar",
    "IRDM": "Iridium",
    "LUNR": "Intuitive Machines",
    "PL": "Planet Labs",
    # AI 資安
    "PANW": "Palo Alto",
    "CRWD": "CrowdStrike",
    "FTNT": "Fortinet",
    "QLYS": "Qualys",
    # 其他持股／追蹤
    "APP": "AppLovin",
    "INTC": "Intel",
    "BE": "Bloom Energy",
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
    ),
    "Accept": "application/json",
}

MAX_BARS = 180


def fetch_symbol(symbol: str, default_name: str) -> dict | None:
    # Yahoo Finance 使用 '-' 代替 '.'（例如 BRK.B -> BRK-B）
    yf_sym = symbol.replace(".", "-")
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/"
        f"{urllib.parse.quote(yf_sym)}?range=1y&interval=1d"
    )
    req = urllib.request.Request(url, headers=HEADERS)

    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    chart = payload.get("chart") or {}
    results = chart.get("result") or []
    if not results:
        raise ValueError("Empty chart result")

    res = results[0]
    timestamps = res.get("timestamp") or []
    quotes = (res.get("indicators") or {}).get("quote") or []
    if not timestamps or not quotes:
        raise ValueError("Missing OHLCV series")

    q = quotes[0]
    opens = q.get("open") or []
    highs = q.get("high") or []
    lows = q.get("low") or []
    closes = q.get("close") or []
    volumes = q.get("volume") or []

    bars = []
    for i, ts in enumerate(timestamps):
        try:
            o, h, l, c = opens[i], highs[i], lows[i], closes[i]
            v = volumes[i] if i < len(volumes) else 0
            if None in (o, h, l, c) or c <= 0:
                continue
            date_str = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
            bars.append({
                "date": date_str,
                "open": round(float(o), 2),
                "high": round(float(h), 2),
                "low": round(float(l), 2),
                "close": round(float(c), 2),
                "volume": max(0, int(v or 0)),
            })
        except (IndexError, TypeError, ValueError):
            continue

    if len(bars) < 20:
        raise ValueError(f"Insufficient valid bars: {len(bars)}")

    bars = bars[-MAX_BARS:]
    meta = res.get("meta") or {}
    name = default_name or meta.get("shortName") or meta.get("longName") or symbol

    return {
        "name": name,
        "last_date": bars[-1]["date"],
        "bars": bars,
    }


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    out_path = root / "data" / "quotes.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # 若既有檔案存在，單檔失敗時保留舊資料
    existing = {}
    if out_path.exists():
        try:
            old = json.loads(out_path.read_text(encoding="utf-8"))
            existing = old.get("tickers") or {}
        except Exception:
            existing = {}

    now_utc = datetime.now(timezone.utc)
    now_adl = now_utc.astimezone(ZoneInfo("Australia/Adelaide"))

    tickers_out = {}
    ok_count = 0
    fail_list = []

    for sym, default_name in DEFAULT_TICKERS.items():
        try:
            data = fetch_symbol(sym, default_name)
            if data:
                tickers_out[sym] = data
                ok_count += 1
                last_close = data["bars"][-1]["close"]
                print(f"[OK]   {sym:<6} {data['last_date']} close={last_close:.2f} bars={len(data['bars'])}")
        except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as err:
            fail_list.append(sym)
            print(f"[WARN] {sym:<6} 抓取失敗：{err}")
            if sym in existing:
                tickers_out[sym] = existing[sym]
                print(f"       保留既有快取資料 ({existing[sym].get('last_date', 'unknown')})")
        except Exception as err:
            fail_list.append(sym)
            print(f"[WARN] {sym:<6} 非預期錯誤：{err}")
            if sym in existing:
                tickers_out[sym] = existing[sym]
        time.sleep(0.35)

    output = {
        "updated_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "updated_at_adelaide": now_adl.strftime("%m/%d %H:%M (Adelaide)"),
        "total_tickers": len(tickers_out),
        "tickers": tickers_out,
    }

    out_path.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"\n完成！成功 {ok_count}/{len(DEFAULT_TICKERS)} 檔，失敗：{fail_list or '無'}")
    print(f"輸出檔案：{out_path}")

    # 只有在全部失敗且無舊資料時才回傳非零
    return 0 if ok_count > 0 or len(tickers_out) > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
