"""Estudo: uma moeda "puxa" a outra? (lead-lag com candles de 5 minutos)

Pergunta: quando o BTC dá um salto forte em 5 min, a SOL/ETH/HYPE ainda sobe DEPOIS,
o suficiente para pagar as taxas?

Método (definido antes de olhar o resultado):
1. Correlação entre o retorno do líder no candle t e o do seguidor nos candles t, t+1, t+2, t+3.
2. Evento = retorno do BTC em 5 min acima do percentil 99 (alta forte) ou abaixo do 1 (queda forte),
   com o limiar calculado SÓ na 1ª metade dos dados e testado na 2ª metade (fora da amostra).
3. Para cada evento: retorno do seguidor do fechamento do candle do evento até 5, 15 e 30 min depois
   (na vida real ainda haveria atraso de execução; isso deixa o teste otimista).
4. Comparar com o custo de ida e volta: 0,2% (taxa de 0,1% por lado; na Coinbase de varejo é maior).

Uso: python scripts/estudo_lead_lag.py [--fonte coinbase|binance]
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--fonte", default="coinbase")
a = ap.parse_args()
pasta = Path("user_data/data") / a.fonte
sufixo = "USD" if a.fonte == "coinbase" else "USDT"
moedas = ["BTC", "ETH", "SOL", "HYPE"]
CUSTO = 0.002

px = {}
for m in moedas:
    f = pasta / f"{m}_{sufixo}-5m.feather"
    if f.exists():
        px[m] = pd.read_feather(f).set_index("date")["close"]
px = pd.DataFrame(px)
ret = np.log(px).diff()
saida = [f"# Lead-lag 5 min ({a.fonte})\n",
         f"Período: {px.index.min():%Y-%m-%d} a {px.index.max():%Y-%m-%d}. Custo ida e volta considerado: {CUSTO:.1%}.\n"]

# 1) correlações defasadas
saida.append("## 1. Correlação: retorno do BTC agora vs. seguidor depois\n")
saida.append("| Seguidor | mesmo candle | +5 min | +10 min | +15 min |\n|---|---|---|---|---|")
for m in moedas[1:]:
    if m not in ret:
        continue
    par = ret[["BTC", m]].dropna()
    cs = [par["BTC"].corr(par[m].shift(-k)) for k in range(4)]
    saida.append(f"| {m} | " + " | ".join(f"{c:+.3f}" for c in cs) + " |")
saida.append("\nAlém disso, o inverso (o seguidor puxando o BTC no candle seguinte):\n")
for m in moedas[1:]:
    if m in ret:
        par = ret[["BTC", m]].dropna()
        saida.append(f"- {m} → BTC +5 min: {par[m].corr(par['BTC'].shift(-1)):+.3f}")

# 2) eventos fora da amostra
saida.append("\n## 2. Saltos fortes do BTC (limiar da 1ª metade, testado na 2ª metade)\n")
saida.append("| Seguidor | Tipo | Eventos | Média +5 min | Média +15 min | Média +30 min | % de vezes que cobriria 0,2% (+15 min) |\n|---|---|---|---|---|---|---|")
for m in moedas[1:]:
    if m not in ret:
        continue
    df = ret[["BTC", m]].dropna()
    meio = df.index[len(df) // 2]
    treino, teste = df[df.index < meio], df[df.index >= meio]
    alto, baixo = treino["BTC"].quantile(0.99), treino["BTC"].quantile(0.01)
    fwd = {k: np.exp(teste[m].rolling(k).sum().shift(-k)) - 1 for k in (1, 3, 6)}
    for nome, mask in (("BTC subiu forte", teste["BTC"] > alto), ("BTC caiu forte", teste["BTC"] < baixo)):
        idx = teste.index[mask]
        if len(idx) == 0:
            continue
        sinal = 1 if "subiu" in nome else -1
        medias = [fwd[k].loc[idx].mean() * 100 for k in (1, 3, 6)]
        cobre = ((fwd[3].loc[idx] * sinal) > CUSTO).mean() * 100
        saida.append(f"| {m} | {nome} | {len(idx)} | " + " | ".join(f"{v:+.3f}%" for v in medias) + f" | {cobre:.0f}% |")

texto = "\n".join(saida) + "\n"
print(texto)
Path("docs").mkdir(exist_ok=True)
Path(f"docs/ESTUDO-LEAD-LAG-{a.fonte}.md").write_text(texto)
