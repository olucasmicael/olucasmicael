"""Teste SEM viés de sobrevivência.

Todo 1º de janeiro escolhe as 10 moedas com maior volume em dólar nos 30 dias ANTERIORES
(só com o que se sabia naquela data), entre ~47 moedas que já foram grandes, incluindo as
que quebraram ou saíram da Binance (LUNA antiga, FTT, EOS, MATIC, WAVES, XMR, BTT...).
Exige 200 dias de histórico antes (a SMA200 precisa). Se a moeda sai da corretora no meio do
ano, a fatia fica congelada no último preço (venda forçada).

Uso (de dentro de trading/): python scripts/universo_sem_vies.py
"""
import glob, sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import carteira_estrategias as c  # noqa: E402

DADOS = Path("user_data/data/binance")
TOP_N = 10
ANOS = range(2019, 2027)  # 2018: nenhuma moeda com 200 dias de histórico em USDT


def carregar_limpo(caminho):
    d = pd.read_feather(caminho).set_index("date")
    buraco = d.index.to_series().diff().dt.days
    corte = buraco[buraco > 3]
    if len(corte):  # saiu da corretora (ou símbolo reaproveitado): corta no 1º buraco
        d = d[d.index < corte.index[0]]
    return d


MOEDAS = {Path(f).name.split("_")[0]: carregar_limpo(f) for f in glob.glob(str(DADOS / "*_USDT-1d.feather"))}


def escolher(ano):
    t0 = pd.Timestamp(f"{ano}-01-01", tz="UTC")
    vols = {}
    for m, d in MOEDAS.items():
        antes = d[d.index < t0]
        if len(antes) < 200 or antes.index[-1] < t0 - pd.Timedelta(days=2):
            continue
        ult = antes.tail(30)
        vols[m] = (ult.close * ult.volume).mean()
    return sorted(vols, key=vols.get, reverse=True)[:TOP_N]


def curva_ano(regra, moedas, ano):
    ini, fim = pd.Timestamp(f"{ano}-01-01", tz="UTC"), pd.Timestamp(f"{ano}-12-31", tz="UTC")
    fatias = []
    for m in moedas:
        d = MOEDAS[m]
        r = c.retorno_diario(d, c.REGRAS[regra](d))
        r = r[(r.index >= ini) & (r.index <= fim)]
        if regra == "Comprar e segurar" and len(r):
            r.iloc[0] -= c.TAXA
        fatias.append((1 + r).cumprod())
    idx = pd.date_range(ini, min(fim, pd.Timestamp("2026-10-31", tz="UTC")), freq="D")
    return pd.concat(fatias, axis=1).reindex(idx).ffill().fillna(1).mean(axis=1)


def encadear(curvas):
    out, base = [], 1.0
    for cv in curvas:
        out.append(cv * base)
        base = out[-1].iloc[-1]
    return pd.concat(out)


def main(taxa=0.001):
    c.TAXA = taxa
    regras = ["Comprar e segurar", "Tendência SMA200", "Donchian 20/10", "RSI(2)"]
    por_regra = {r: [] for r in regras}
    linhas_ano = []
    for ano in ANOS:
        moedas = escolher(ano)
        linhas_ano.append(f"| {ano} | {', '.join(moedas)} |")
        for r in regras:
            por_regra[r].append(curva_ano(r, moedas, ano))
    total = {r: encadear(v) for r, v in por_regra.items()}
    total["Combinada 50% SMA200 + 50% RSI(2)"] = c.combinar(total["Tendência SMA200"], total["RSI(2)"])
    return total, linhas_ano


if __name__ == "__main__":
    texto = ["# Teste sem viés de sobrevivência (gerado por scripts/universo_sem_vies.py)\n",
             "Top 10 por volume no dia 1º de cada ano, entre ~47 moedas que já foram grandes (inclui as que quebraram). "
             "Dados Binance global, jan/2019 a out/2026. Queda medida dia a dia.\n"]
    for taxa in (0.001, 0.003):
        total, linhas_ano = main(taxa)
        texto.append(f"\n## Taxa {taxa:.1%} por operação\n\n| Estratégia | Resultado | Ao ano | Pior queda | Retorno/queda |\n|---|---|---|---|---|")
        for r, cv in total.items():
            s = c.resumo(cv)
            texto.append(f"| {r} | {s['Resultado']} | {s['Ao ano']} | {s['Pior queda (dia a dia)']} | {s['Retorno/queda']} |")
    texto.append("\n## Moedas escolhidas em cada ano (só com informação da época)\n\n| Ano | Top 10 por volume |\n|---|---|")
    texto += linhas_ano
    saida = "\n".join(texto) + "\n"
    print(saida)
    Path("docs/RESULTADOS-SEM-VIES.md").write_text(saida)
