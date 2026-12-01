"""Baixa candles públicos da Coinbase (sem chave). Uso:
  python scripts/baixar_coinbase.py --produto HYPE-USD --granularidade 300 --inicio 2025-11-01 --fim 2026-11-01
Salva em user_data/data/coinbase/<BASE>_USD-<tf>.feather
"""
import argparse, json, os, ssl, time, urllib.request
from pathlib import Path
import pandas as pd

CTX = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))
TF = {60: "1m", 300: "5m", 900: "15m", 3600: "1h", 86400: "1d"}

ap = argparse.ArgumentParser()
ap.add_argument("--produto", required=True)
ap.add_argument("--granularidade", type=int, default=300)
ap.add_argument("--inicio", required=True)
ap.add_argument("--fim", required=True)
a = ap.parse_args()
passo = pd.Timedelta(seconds=a.granularidade * 300)
t, fim, linhas = pd.Timestamp(a.inicio, tz="UTC"), pd.Timestamp(a.fim, tz="UTC"), []
while t < fim:
    t2 = min(t + passo, fim)
    url = (f"https://api.exchange.coinbase.com/products/{a.produto}/candles?granularity={a.granularidade}"
           f"&start={t.isoformat()}&end={t2.isoformat()}")
    req = urllib.request.Request(url, headers={"User-Agent": "lab-backtest/1.0"})
    for tentativa in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
                linhas += json.load(r)
            break
        except Exception as e:
            time.sleep(2 ** tentativa)
    t = t2
    time.sleep(0.15)
df = pd.DataFrame(linhas, columns=["t", "low", "high", "open", "close", "volume"]).drop_duplicates("t").sort_values("t")
df["date"] = pd.to_datetime(df["t"], unit="s", utc=True)
df = df[["date", "open", "high", "low", "close", "volume"]].reset_index(drop=True)
out = Path("user_data/data/coinbase"); out.mkdir(parents=True, exist_ok=True)
f = out / f"{a.produto.replace('-', '_')}-{TF[a.granularidade]}.feather"
df.to_feather(f)
print(f"{f}: {len(df)} candles, {df.date.min()} a {df.date.max()}")
