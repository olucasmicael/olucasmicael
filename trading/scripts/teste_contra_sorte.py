"""Teste contra sorte: Probabilistic e Deflated Sharpe Ratio (Bailey & López de Prado, 2014).

Ideia: se você testa N estratégias, a melhor delas vai parecer boa mesmo sem vantagem real.
O DSR mede a probabilidade de o Sharpe verdadeiro ser positivo DEPOIS de descontar quantas
tentativas fizemos, e também a assimetria e as caudas gordas dos retornos.

DSR > 0,95 = forte evidência; 0,5 a 0,95 = inconclusivo; < 0,5 = provavelmente sorte.

Uso (de dentro de trading/): python scripts/teste_contra_sorte.py
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis

sys.path.insert(0, str(Path(__file__).parent))
import carteira_estrategias as c  # noqa: E402
import universo_sem_vies as u  # noqa: E402

EULER = 0.5772156649
# Contamos com folga TODAS as tentativas feitas no projeto até aqui: 4 regras + combinada + regra
# de lead-lag + a 1ª estratégia de 1h, testadas em vários universos ≈ 20 tentativas.
N_TENTATIVAS = 20


def sharpe_diario(r):
    r = r.dropna()
    return r.mean() / r.std(ddof=1)


def psr(r, sr_ref=0.0):
    r = r.dropna()
    sr, t = sharpe_diario(r), len(r)
    g3, g4 = skew(r), kurtosis(r, fisher=False)
    return norm.cdf((sr - sr_ref) * np.sqrt(t - 1) / np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))


def sr_esperado_max(var_sr, n):
    return np.sqrt(var_sr) * ((1 - EULER) * norm.ppf(1 - 1 / n) + EULER * norm.ppf(1 - 1 / (n * np.e)))


def avaliar(curvas, titulo):
    rets = {k: v.pct_change().dropna() for k, v in curvas.items()}
    srs = {k: sharpe_diario(r) for k, r in rets.items() if k != "Comprar e segurar"}
    sr0 = sr_esperado_max(np.var(list(srs.values()), ddof=1), N_TENTATIVAS)
    linhas = [f"\n## {titulo}\n",
              f"Sharpe diário que a MELHOR de {N_TENTATIVAS} tentativas teria só por sorte: {sr0:.4f} "
              f"(≈ {sr0*np.sqrt(365):.2f} ao ano)\n",
              "| Estratégia | Sharpe anual | Chance de Sharpe > 0 (PSR) | DSR (descontando tentativas) | Veredito |",
              "|---|---|---|---|---|"]
    for k, r in rets.items():
        sr = sharpe_diario(r)
        p0 = psr(r)
        d = psr(r, sr0)
        veredito = "forte" if d > 0.95 else "inconclusivo" if d > 0.5 else "provável sorte"
        if k == "Comprar e segurar":
            d, veredito = float("nan"), "referência"
        linhas.append(f"| {k} | {sr*np.sqrt(365):.2f} | {p0:.2f} | {'—' if np.isnan(d) else f'{d:.2f}'} | {veredito} |")
    return linhas


def main():
    c.TAXA = 0.001
    c.DADOS = Path("user_data/data/binance")
    btceth = {r: c.curva(r, ["BTC", "ETH"], "2018-01-01", "2026-10-31") for r in c.REGRAS}
    btceth["Combinada"] = c.combinar(btceth["Tendência SMA200"], btceth["RSI(2)"])
    amplo, _ = u.main(0.001)
    texto = ["# Teste contra sorte (Deflated Sharpe Ratio)\n",
             f"Tentativas consideradas: {N_TENTATIVAS} (contagem com folga de tudo que testamos). Taxa 0,1%."]
    texto += avaliar(btceth, "BTC+ETH, jan/2018 a out/2026")
    texto += avaliar(amplo, "Universo sem viés (top 10 por volume a cada ano), jan/2019 a out/2026")
    saida = "\n".join(texto) + "\n"
    print(saida)
    Path("docs/TESTE-CONTRA-SORTE.md").write_text(saida)


if __name__ == "__main__":
    main()
