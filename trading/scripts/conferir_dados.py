"""Confere a qualidade dos dados antes de confiar em qualquer backtest.

1. Buracos e candles sem volume nos dados horários da corretora do laboratório.
2. Fechamento diário comparado com Coinbase (USD) e CoinGecko (USD), fontes independentes.

Uso: python scripts/conferir_dados.py [--exchange binanceus]
Só usa endpoints públicos. Não precisa de chave.
"""
import argparse, json, ssl, os, urllib.request
from pathlib import Path
import pandas as pd

PARES = {"BTC/USDT": ("BTC-USD", "bitcoin"), "ETH/USDT": ("ETH-USD", "ethereum"), "SOL/USDT": ("SOL-USD", "solana")}
CTX = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lab-backtest/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)


def coinbase_diario(produto, dias=290):
    fim = pd.Timestamp.now("UTC").normalize()
    ini = fim - pd.Timedelta(days=dias)
    url = (f"https://api.exchange.coinbase.com/products/{produto}/candles"
           f"?granularity=86400&start={ini.isoformat()}&end={fim.isoformat()}")
    df = pd.DataFrame(get_json(url), columns=["t", "low", "high", "open", "close", "volume"])
    df["date"] = pd.to_datetime(df["t"], unit="s", utc=True)
    return df.set_index("date")["close"].sort_index()


def coingecko_diario(coin_id, dias=290):
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart?vs_currency=usd&days={dias}&interval=daily"
    df = pd.DataFrame(get_json(url)["prices"], columns=["t", "close"])
    df["date"] = pd.to_datetime(df["t"], unit="ms", utc=True).dt.normalize()
    # CoinGecko marca o ponto à 00:00 com o preço daquele instante = fechamento do dia anterior.
    s = df.drop_duplicates("date", keep="last").set_index("date")["close"]
    s.index = s.index - pd.Timedelta(days=1)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exchange", default="binanceus")
    a = ap.parse_args()
    base = Path("user_data/data") / a.exchange
    print(f"# Qualidade dos dados: {a.exchange}\n")
    for par, (cb, cg) in PARES.items():
        nome = par.replace("/", "_")
        h = pd.read_feather(base / f"{nome}-1h.feather").set_index("date")
        esperado = pd.date_range(h.index.min(), h.index.max(), freq="1h")
        faltando = len(esperado.difference(h.index))
        sem_vol = int((h["volume"] == 0).sum())
        d = pd.read_feather(base / f"{nome}-1d.feather").set_index("date")["close"]
        print(f"## {par}")
        print(f"- Horário: {len(h)} candles de {h.index.min():%Y-%m-%d} a {h.index.max():%Y-%m-%d}")
        print(f"- Candles faltando: {faltando} ({faltando/len(esperado):.2%}) | sem volume: {sem_vol} ({sem_vol/len(h):.2%})")
        for fonte, fn, arg in (("Coinbase", coinbase_diario, cb), ("CoinGecko", coingecko_diario, cg)):
            try:
                ref = fn(arg)
            except Exception as e:  # fonte fora do ar não deve derrubar a checagem
                print(f"- {fonte}: indisponível ({e})")
                continue
            j = pd.concat([d.rename("lab"), ref.rename("ref")], axis=1, join="inner").dropna()
            j = j[j.index < pd.Timestamp.now("UTC").normalize()]  # dia de hoje ainda não fechou
            dif = (j["lab"] / j["ref"] - 1).abs() * 100
            print(f"- vs {fonte} ({len(j)} dias): diferença mediana {dif.median():.3f}% | máxima {dif.max():.3f}% em {dif.idxmax():%Y-%m-%d}")
        print()


if __name__ == "__main__":
    main()
