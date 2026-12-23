import json
import os
import urllib.request
from datetime import datetime, timezone

URL = f"https://query1.finance.yahoo.com/v8/finance/chart/NTAP?range=6mo&interval=1d&events=history&_={int(datetime.now(timezone.utc).timestamp())}"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(request, timeout=30) as response:
    payload = json.load(response)

result = payload["chart"]["result"][0]
timestamps = result.get("timestamp") or []
closes = result["indicators"]["quote"][0].get("close") or []
prices = []
for timestamp, close in zip(timestamps, closes):
    if close is None:
        continue
    date = datetime.fromtimestamp(timestamp, timezone.utc).date().isoformat()
    prices.append({"date": date, "close": round(float(close), 4)})

prices.sort(key=lambda item: item["date"])
os.makedirs("data", exist_ok=True)
with open("data/ntap.json", "w", encoding="utf-8") as output:
    json.dump({
        "symbol": "NTAP",
        "currency": "USD",
        "source": "Yahoo Finance chart endpoint",
        "updatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "prices": prices
    }, output, indent=2)
    output.write("\n")
print(f"Updated {len(prices)} daily closing prices")
