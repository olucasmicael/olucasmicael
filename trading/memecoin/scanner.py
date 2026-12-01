"""Scanner de memecoins (Solana) EM PAPEL: nunca compra, nunca toca em carteira, não usa chave.

O que faz, em loop:
1. Pega tokens novos que aparecem no DexScreener (perfis e boosts recentes da Solana).
2. Para cada um, lê o relatório público do RugCheck e aplica os CHECKS (definidos antes de rodar):
   - mint authority desativada (ninguém pode criar mais tokens)
   - freeze authority desativada (ninguém pode congelar sua carteira)
   - liquidez travada ou queimada >= 90%
   - 10 maiores carteiras (fora pool e curva) <= 30% do total
   - redes de "insiders" ligadas entre si <= 10% do total
   - criador com <= 5% do total
   - não marcado como "rugged" e sem risco de nível "danger"
   - liquidez >= US$ 10 mil
3. Registra o preço no momento da detecção ("compra de papel") para TODOS, aprovados e reprovados
   (o grupo reprovado é o controle: mostra se os checks ajudam mesmo).
4. Volta depois de 15 min, 1 h, 6 h e 24 h para anotar o preço e calcular o que teria acontecido.

Telegram (opcional): com TELEGRAM_TOKEN e TELEGRAM_CHAT_ID no ambiente, avisa cada aprovado.
Uso:  python memecoin/scanner.py               (roda para sempre; Ctrl+C para parar)
      python memecoin/scanner.py --minutos 60  (roda 60 minutos e para)
"""
import argparse, json, os, sqlite3, ssl, time, urllib.parse, urllib.request
from pathlib import Path

CTX = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE"))
DB = Path(os.environ.get("MEMECOIN_DB", "user_data/memecoin/scanner.sqlite"))
HORIZONTES = {"15m": 15 * 60, "1h": 3600, "6h": 6 * 3600, "24h": 24 * 3600}
REGRAS = {"lp_travada_min": 90, "top10_max": 30, "insiders_max": 10, "criador_max": 5, "liquidez_min": 10_000}


def get(url, tentativas=3):
    for i in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "lab-memecoin-paper/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
                return json.load(r)
        except Exception as e:  # rede instável ou limite de requisições: espera e tenta de novo
            if i == tentativas - 1:
                raise
            time.sleep(3 * (i + 1))


def db():
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS tokens(
        mint TEXT PRIMARY KEY, nome TEXT, origem TEXT, detectado REAL, preco0 REAL, mcap0 REAL, liquidez0 REAL,
        aprovado INTEGER, motivos TEXT, detalhes TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS precos(mint TEXT, horizonte TEXT, ts REAL, preco REAL,
        PRIMARY KEY(mint, horizonte))""")
    return con


def candidatos():
    vistos = []
    for url in ("https://api.dexscreener.com/token-profiles/latest/v1",
                "https://api.dexscreener.com/token-boosts/latest/v1"):
        try:
            for x in get(url):
                if x.get("chainId") == "solana" and x.get("tokenAddress"):
                    vistos.append((x["tokenAddress"], "perfil" if "profiles" in url else "boost"))
        except Exception as e:
            print("aviso: DexScreener", url, e)
    return vistos


def mercado(mints):
    """Preço, market cap, liquidez e nome do par mais líquido de cada token (até 30 por chamada)."""
    out = {}
    for i in range(0, len(mints), 30):
        lote = ",".join(mints[i:i + 30])
        try:
            pares = get(f"https://api.dexscreener.com/tokens/v1/solana/{lote}")
        except Exception as e:
            print("aviso: preços", e)
            continue
        for p in pares:
            m = p["baseToken"]["address"]
            liq = (p.get("liquidity") or {}).get("usd") or 0
            if m not in out or liq > out[m]["liq"]:
                out[m] = {"preco": float(p.get("priceUsd") or 0), "mcap": p.get("marketCap") or p.get("fdv") or 0,
                          "liq": liq, "nome": p["baseToken"].get("symbol", "?"), "criado": p.get("pairCreatedAt")}
    return out


def checar(mint):
    r = get(f"https://api.rugcheck.xyz/v1/tokens/{mint}/report")
    supply = float((r.get("token") or {}).get("supply") or 0) or 1
    conhecidas = set((r.get("knownAccounts") or {}).keys())
    pools = {mk.get("pubkey") for mk in (r.get("markets") or [])} | conhecidas
    holders = [h for h in (r.get("topHolders") or []) if h.get("owner") not in pools and h.get("address") not in pools]
    top10 = sum(h.get("pct", 0) for h in holders[:10])
    insiders = min(100.0, sum(n.get("currentHolding", 0) for n in (r.get("insiderNetworks") or [])) / supply * 100)  # redes podem se sobrepor
    criador = float(r.get("creatorBalance") or 0) / supply * 100
    lp = max([((mk.get("lp") or {}).get("lpLockedPct") or 0) for mk in (r.get("markets") or [])] or [0])
    perigos = [x.get("name") for x in (r.get("risks") or []) if x.get("level") == "danger"]
    liq = float(r.get("totalMarketLiquidity") or 0)
    motivos = []
    if r.get("mintAuthority"): motivos.append("mint ativa")
    if r.get("freezeAuthority"): motivos.append("freeze ativa")
    if lp < REGRAS["lp_travada_min"]: motivos.append(f"LP travada {lp:.0f}%")
    if top10 > REGRAS["top10_max"]: motivos.append(f"top10 {top10:.0f}%")
    if insiders > REGRAS["insiders_max"]: motivos.append(f"insiders {insiders:.0f}%")
    if criador > REGRAS["criador_max"]: motivos.append(f"criador {criador:.0f}%")
    if r.get("rugged"): motivos.append("rugged")
    if perigos: motivos.append("perigo: " + ", ".join(perigos[:3]))
    if liq < REGRAS["liquidez_min"]: motivos.append(f"liquidez US$ {liq:,.0f}")
    detalhes = {"lp_travada": lp, "top10": round(top10, 1), "insiders": round(insiders, 1), "criador": round(criador, 2),
                "liquidez": round(liq), "holders": r.get("totalHolders"), "plataforma": r.get("deployPlatform") or r.get("launchpad")}
    return motivos, detalhes


def telegram(texto):
    tok, chat = os.environ.get("TELEGRAM_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not (tok and chat):
        return
    dados = urllib.parse.urlencode({"chat_id": chat, "text": texto, "disable_web_page_preview": "true"}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage", data=dados, timeout=20, context=CTX)
    except Exception as e:
        print("aviso: telegram", e)


def ciclo(con):
    agora = time.time()
    conhecidos = {m for (m,) in con.execute("SELECT mint FROM tokens")}
    novos = [(m, o) for m, o in dict(candidatos()).items() if m not in conhecidos]
    if novos:
        info = mercado([m for m, _ in novos])
        for m, origem in novos:
            if m not in info or not info[m]["preco"]:
                continue
            try:
                motivos, det = checar(m)
            except Exception as e:
                print("aviso: rugcheck", m, e)
                continue
            i = info[m]
            ok = int(not motivos)
            con.execute("INSERT OR IGNORE INTO tokens VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (m, i["nome"], origem, agora, i["preco"], i["mcap"], i["liq"], ok, "; ".join(motivos), json.dumps(det)))
            con.commit()
            print(f"{'APROVADO ' if ok else 'reprovado'} {i['nome']:>10} mcap US$ {i['mcap']:>12,.0f} | {'; '.join(motivos) or 'passou em tudo'}")
            if ok:
                telegram(f"📝 [PAPEL] Memecoin aprovada nos checks: {i['nome']}\nMcap US$ {i['mcap']:,.0f} · Liquidez US$ {i['liq']:,.0f}\n"
                         f"https://dexscreener.com/solana/{m}\nNão é compra. Só observação.")
            time.sleep(1.5)  # gentileza com a API pública do RugCheck
    # acompanhamento: anota o preço quando cada horizonte vence
    pend = []
    for (m, det_ts) in con.execute("SELECT mint, detectado FROM tokens"):
        for h, seg in HORIZONTES.items():
            if agora >= det_ts + seg and not con.execute("SELECT 1 FROM precos WHERE mint=? AND horizonte=?", (m, h)).fetchone():
                pend.append((m, h))
    if pend:
        info = mercado(sorted({m for m, _ in pend}))
        for m, h in pend:
            preco = info.get(m, {}).get("preco", 0.0)  # sem par/preço = token sumiu: conta como -100%
            con.execute("INSERT OR IGNORE INTO precos VALUES(?,?,?,?)", (m, h, agora, preco))
        con.commit()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutos", type=float, default=0, help="0 = para sempre")
    ap.add_argument("--intervalo", type=int, default=120, help="segundos entre ciclos")
    a = ap.parse_args()
    con = db()
    fim = time.time() + a.minutos * 60 if a.minutos else float("inf")
    print(f"Scanner em PAPEL iniciado. Banco: {DB}")
    while time.time() < fim:
        try:
            ciclo(con)
        except Exception as e:
            print("erro no ciclo (segue):", e)
        time.sleep(a.intervalo)


if __name__ == "__main__":
    main()
