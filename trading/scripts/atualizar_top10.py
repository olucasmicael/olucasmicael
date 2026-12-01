"""Atualiza a lista de moedas do bot: as 10 de maior volume médio nos últimos 30 dias (par USDT).

É a MESMA regra do teste sem viés de sobrevivência. Rode no dia 1º de janeiro (ou quando quiser
reavaliar) e reinicie o bot. Só usa dados públicos, sem chave.

Uso:
  python scripts/atualizar_top10.py                       # Binance global (do Brasil)
  python scripts/atualizar_top10.py --base https://api.binance.us   # teste de fora do Brasil
  python scripts/atualizar_top10.py --gravar user_data/config.donchian.json
"""
import argparse, json, os, ssl, time, urllib.request

CTX = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))
ESTAVEIS = {"USDC", "FDUSD", "TUSD", "BUSD", "USDP", "DAI", "EUR", "TRY", "BRL", "USD1", "RLUSD", "PYUSD", "USDE",
            "XUSD", "UST", "USTC", "AEUR", "EURI", "PAXG", "WBTC", "WBETH", "BFUSD"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lab-bot/1.0"})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://api.binance.com")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--gravar", help="caminho do config do freqtrade para atualizar pair_whitelist")
    a = ap.parse_args()
    tick = get(f"{a.base}/api/v3/ticker/24hr")
    cands = [t for t in tick if t["symbol"].endswith("USDT")]
    cands = [t for t in cands if t["symbol"][:-4] not in ESTAVEIS and not t["symbol"][:-4].endswith(("UP", "DOWN", "BULL", "BEAR"))]
    cands = sorted(cands, key=lambda t: float(t["quoteVolume"]), reverse=True)[:40]
    vol30 = {}
    for t in cands:
        k = get(f"{a.base}/api/v3/klines?symbol={t['symbol']}&interval=1d&limit=31")[:-1]  # ignora o dia aberto
        if len(k) < 30:
            continue  # menos de 30 dias de histórico: muito nova
        vol30[t["symbol"][:-4]] = sum(float(x[7]) for x in k) / len(k)  # volume em USDT
        time.sleep(0.05)
    top = sorted(vol30, key=vol30.get, reverse=True)[: a.n]
    pares = [f"{m}/USDT" for m in top]
    print("Top por volume médio de 30 dias:")
    for m in top:
        print(f"  {m:8} US$ {vol30[m]/1e6:,.0f} mi/dia")
    if a.gravar:
        cfg = json.load(open(a.gravar))
        cfg["exchange"]["pair_whitelist"] = pares
        json.dump(cfg, open(a.gravar, "w"), indent=2, ensure_ascii=False)
        print(f"Gravado em {a.gravar}. Reinicie o bot.")


if __name__ == "__main__":
    main()
