"""Simulador independente (sem freqtrade) com queda medida DIA A DIA, posições abertas incluídas.

Para cada moeda e cada estratégia gera a posição diária (0 ou 1):
- sinal no fechamento do dia D, execução na ABERTURA do dia D+1 (sem olhar o futuro);
- taxa de 0,1% a cada compra e a cada venda;
- capital dividido igualmente entre as moedas ("fatias" independentes).

A carteira combinada põe metade em cada estratégia, rebalanceada uma vez por mês.

Uso (de dentro de trading/):  python scripts/carteira_estrategias.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import talib

DADOS = Path("user_data/data/binance")
TAXA = 0.001
PERIODOS = {  # definidos ANTES de olhar os resultados
    "2018–2019 (queda e recuperação)": ("2018-01-01", "2019-12-31"),
    "2020–2021 (alta)": ("2020-01-01", "2021-12-31"),
    "2022–2024": ("2022-01-01", "2024-12-31"),
    "2025–out/2026": ("2025-01-01", "2026-10-31"),
}


def carregar(par):
    return pd.read_feather(DADOS / f"{par}_USDT-1d.feather").set_index("date")


# ---------- regras (as mesmas das estratégias do freqtrade) ----------
def alvo_sma200(d):
    sma = talib.SMA(d.close.values, 200)
    return pd.Series(np.where(d.close.values > sma, 1, 0), d.index)


def alvo_rsi2(d):
    c = d.close.values
    sma200, sma5, rsi = talib.SMA(c, 200), talib.SMA(c, 5), talib.RSI(c, 2)
    pos, out = 0, []
    for i in range(len(c)):
        if pos == 0 and c[i] > sma200[i] and rsi[i] < 10:
            pos = 1
        elif pos == 1 and c[i] > sma5[i]:
            pos = 0
        out.append(pos)
    return pd.Series(out, d.index)


def alvo_donchian(d):
    mx = d.high.rolling(20).max().shift(1).values
    mn = d.low.rolling(10).min().shift(1).values
    c, pos, out = d.close.values, 0, []
    for i in range(len(c)):
        if pos == 0 and c[i] > mx[i]:
            pos = 1
        elif pos == 1 and c[i] < mn[i]:
            pos = 0
        out.append(pos)
    return pd.Series(out, d.index)


REGRAS = {"Tendência SMA200": alvo_sma200, "Donchian 20/10": alvo_donchian, "RSI(2)": alvo_rsi2,
          "Comprar e segurar": lambda d: pd.Series(1, d.index)}


def retorno_diario(d, alvo):
    """Retorno diário marcado a mercado. A posição decidida no fechamento de D vale a partir da abertura de D+1."""
    pos = alvo.shift(1).fillna(0)                       # posição em vigor durante o dia
    troca = pos.diff().fillna(pos)                       # +1 compra na abertura, -1 venda na abertura
    r_aberto = d.close / d.open - 1                      # abertura -> fechamento do dia
    r_noite = d.open / d.close.shift(1) - 1              # fechamento anterior -> abertura
    pos_ontem = pos.shift(1).fillna(0)
    r = pos_ontem * r_noite.fillna(0)                    # quem dormiu comprado pega o gap
    r = (1 + r) * (1 + pos * r_aberto) - 1
    r -= troca.abs() * TAXA
    return r


def curva(regra, pares, ini, fim):
    ini, fim = pd.Timestamp(ini, tz="UTC"), pd.Timestamp(fim, tz="UTC")
    fatias = []
    for p in pares:
        d = carregar(p)
        r = retorno_diario(d, REGRAS[regra](d))
        r = r[(r.index >= ini) & (r.index <= fim)]
        if regra == "Comprar e segurar" and len(r):
            r.iloc[0] -= TAXA                             # compra no 1º dia
        fatias.append((1 + r).cumprod())
    return pd.concat(fatias, axis=1).ffill().fillna(1).mean(axis=1)


def combinar(c1, c2):
    """50/50 rebalanceado no 1º dia de cada mês."""
    r1, r2 = c1.pct_change().fillna(0), c2.pct_change().fillna(0)
    valor, w1, out = 1.0, 0.5, []
    mes = None
    for t in r1.index:
        if t.month != mes:
            w1, mes = 0.5, t.month
        v1, v2 = valor * w1 * (1 + r1[t]), valor * (1 - w1) * (1 + r2[t])
        valor = v1 + v2
        w1 = v1 / valor
        out.append(valor)
    return pd.Series(out, r1.index)


def resumo(c):
    anos = max((c.index[-1] - c.index[0]).days / 365.25, 1e-9)
    total = c.iloc[-1] - 1
    queda = (c / c.cummax() - 1).min()
    anual = (1 + total) ** (1 / anos) - 1
    return {"Resultado": f"{total*100:+.0f}%", "Ao ano": f"{anual*100:+.0f}%",
            "Pior queda (dia a dia)": f"{queda*100:.0f}%",
            "Retorno/queda": f"{anual/abs(queda):.2f}" if queda else "—"}


def main():
    linhas = []
    for pares in (["BTC", "ETH"], ["BTC", "ETH", "SOL"]):
        for nome, (ini, fim) in PERIODOS.items():
            if "SOL" in pares and ini < "2022":
                continue  # SOL não tem 200 dias de histórico antes de 2021
            curvas = {r: curva(r, pares, ini, fim) for r in REGRAS}
            curvas["Combinada 50% SMA200 + 50% RSI(2)"] = combinar(curvas["Tendência SMA200"], curvas["RSI(2)"])
            for r, c in curvas.items():
                linhas.append({"Moedas": "+".join(pares), "Período": nome, "Estratégia": r, **resumo(c)})
    df = pd.DataFrame(linhas)
    print(df.to_string(index=False))
    Path("docs/RESULTADOS-CARTEIRA.md").write_text(
        "# Histórico longo e carteira combinada (gerado por scripts/carteira_estrategias.py)\n\n"
        "Dados: Binance global (data.binance.vision), candles diários. Taxa 0,1% por lado. "
        "Sinal no fechamento, execução na abertura seguinte. **Queda medida dia a dia com posições abertas.**\n"
        "Retorno/queda = retorno anual ÷ pior queda (quanto maior, melhor; acima de 1 é muito bom).\n\n"
        + df.to_markdown(index=False) + "\n")


if __name__ == "__main__":
    main()
