"""Baixa candles históricos públicos de data.binance.vision e salva no formato do freqtrade.

Não usa API key nem conta. Uso:
  python scripts/baixar_dados_binance.py --pares BTC/USDT ETH/USDT --timeframe 1h --inicio 2022-01 --fim 2026-10
"""
import argparse, io, sys, urllib.request, zipfile
from pathlib import Path
import pandas as pd

BASE = "https://data.binance.vision/data/spot/monthly/klines"

def meses(inicio, fim):
    p = pd.Period(inicio, "M")
    while p <= pd.Period(fim, "M"):
        yield p.strftime("%Y-%m"); p += 1

def baixar(par, tf, inicio, fim):
    sym = par.replace("/", "")
    partes = []
    for m in meses(inicio, fim):
        url = f"{BASE}/{sym}/{tf}/{sym}-{tf}-{m}.zip"
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                z = zipfile.ZipFile(io.BytesIO(r.read()))
        except Exception as e:
            print(f"  {m}: indisponível ({e})"); continue
        df = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=range(6),
                         names=["date", "open", "high", "low", "close", "volume"])
        df = df[pd.to_numeric(df["date"], errors="coerce").notna()].astype(float)
        # A Binance passou a usar microssegundos em 2025; normaliza para milissegundos.
        df.loc[df["date"] > 1e14, "date"] //= 1000
        partes.append(df)
        print(f"  {m}: {len(df)} candles")
    if not partes:
        sys.exit(f"Nenhum dado para {par}")
    df = pd.concat(partes).drop_duplicates("date").sort_values("date")
    df["date"] = pd.to_datetime(df["date"], unit="ms", utc=True)
    return df.reset_index(drop=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pares", nargs="+", default=["BTC/USDT", "ETH/USDT"])
    ap.add_argument("--timeframe", default="1h")
    ap.add_argument("--inicio", default="2022-01")
    ap.add_argument("--fim", default="2026-10")
    ap.add_argument("--destino", default="user_data/data/binance")
    a = ap.parse_args()
    Path(a.destino).mkdir(parents=True, exist_ok=True)
    for par in a.pares:
        print(par)
        df = baixar(par, a.timeframe, a.inicio, a.fim)
        out = Path(a.destino) / f"{par.replace('/', '_')}-{a.timeframe}.feather"
        df.to_feather(out)
        print(f"  -> {out} ({len(df)} candles, {df.date.min()} a {df.date.max()})")
