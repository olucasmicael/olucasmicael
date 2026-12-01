"""Lista de OBSERVAÇÃO de moedas "blue chip": critérios objetivos, sem hype. O bot NÃO opera essas
moedas; só entram na lista de trading se passarem pela regra do top 10 por volume.

Critérios (todos com dados públicos, sem chave):
1. Top 50 em valor de mercado (CoinGecko).
2. Não é stablecoin nem token "embrulhado"/staking (cópia de outra moeda).
3. Listada na Coinbase E na Kraken: duas corretoras reguladas nos EUA que fazem due diligence antes de listar.
4. Pelo menos 2 anos de negociação (arquivo diário da Binance de 24 meses atrás existe).
5. Volume médio de 24h ≥ US$ 50 milhões (liquidez para entrar e sair sem distorcer o preço).
Memecoins são marcadas como tal (passar nos critérios não as torna "seguras").

Uso: python scripts/watchlist_bluechips.py   (gera docs/WATCHLIST-BLUECHIPS.md)
"""
import json, os, ssl, urllib.request
from datetime import date
from pathlib import Path

CTX = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))
EXCLUIR = {"usdt", "usdc", "dai", "fdusd", "tusd", "usde", "usds", "pyusd", "usd1", "rlusd", "bfusd", "susde",
           "wbtc", "weth", "steth", "wsteth", "weeth", "cbbtc", "wbeth", "reth", "jitosol", "msol", "bnsol",
           "lbtc", "solvbtc", "clbtc", "tbtc", "xaut", "paxg", "buidl", "usdtb", "syrupusdc", "bsc-usd", "usdf"}
MEMES = {"doge", "shib", "pepe", "bonk", "wif", "floki", "trump", "pengu", "fartcoin", "spx", "brett", "popcat"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lab-watchlist/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)


def existe(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "lab-watchlist/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
            return r.status == 200
    except Exception:
        return False


def main():
    top = get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=50&page=1")
    coinbase = {p["base_currency"].lower() for p in get("https://api.exchange.coinbase.com/products")
                if p["quote_currency"] in ("USD", "USDT", "USDC") and p.get("status") == "online"}
    kraken_raw = get("https://api.kraken.com/0/public/AssetPairs")["result"].values()
    kraken = {p["wsname"].split("/")[0].lower() for p in kraken_raw if "wsname" in p}
    kraken |= {"btc" if k == "xbt" else k for k in kraken}
    hoje = date.today()
    m24 = date(hoje.year - 2, hoje.month, 1).strftime("%Y-%m")
    linhas = []
    for c in top:
        s = c["symbol"].lower()
        if s in EXCLUIR or (c.get("current_price") and 0.97 < c["current_price"] < 1.03):
            continue
        cb, kr = s in coinbase, s in kraken
        idade = existe(f"https://data.binance.vision/data/spot/monthly/klines/{s.upper()}USDT/1d/{s.upper()}USDT-1d-{m24}.zip")
        vol_ok = (c.get("total_volume") or 0) >= 50e6
        passa = cb and kr and idade and vol_ok
        linhas.append((c["market_cap_rank"], c["symbol"].upper(), c["name"], cb, kr, idade, c.get("total_volume") or 0,
                       c.get("ath_change_percentage") or 0, passa, s in MEMES))
    ok = lambda b: "✅" if b else "❌"
    out = [f"# Lista de observação blue chip ({hoje:%d/%m/%Y})\n",
           "Gerada por `scripts/watchlist_bluechips.py`. **Não é recomendação.** O bot só opera moedas que entram no top 10 por volume.\n",
           "| # | Moeda | Coinbase | Kraken | ≥2 anos | Volume 24h | Distância do topo histórico | Passa? |",
           "|---|---|---|---|---|---|---|---|"]
    for r in linhas:
        nome = f"{r[1]} ({r[2]})" + (" 🐸 memecoin" if r[9] else "")
        out.append(f"| {r[0]} | {nome} | {ok(r[3])} | {ok(r[4])} | {ok(r[5])} | US$ {r[6]/1e6:,.0f} mi | {r[7]:.0f}% | {'**SIM**' if r[8] else 'não'} |")
    out.append("\n'≥2 anos' só é verificado para moedas listadas na Binance. ❌ pode significar só que não está na Binance.")
    texto = "\n".join(out) + "\n"
    print(texto)
    Path("docs").mkdir(exist_ok=True)
    Path("docs/WATCHLIST-BLUECHIPS.md").write_text(texto)


if __name__ == "__main__":
    main()
