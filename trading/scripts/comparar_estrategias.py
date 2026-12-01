"""Roda várias estratégias na MESMA régua e compara com comprar e segurar.

Uso (de dentro de trading/):
  python scripts/comparar_estrategias.py
Gera docs/RESULTADOS-ESTRATEGIAS.md com a tabela.
"""
import subprocess, sys
from pathlib import Path
import pandas as pd
from freqtrade.data.btanalysis import get_latest_backtest_filename, load_backtest_stats

CONFIG = "user_data/config.lab.json"
EXCHANGE = "binanceus"
PARES = ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
PERIODOS = {"2022–2024": ("20220101", "20241231"), "2025–nov/2026": ("20250101", "20261129")}
ESTRATEGIAS = {  # nome: timeframe
    "ClassicaTendenciaSMA200": "1d",
    "ClassicaDonchian": "1d",
    "ClassicaRSI2": "1d",
    "TendenciaPullback": "1h",
}
FREQTRADE = str(Path(sys.executable).with_name("freqtrade"))
RESULTADOS = Path("user_data/backtest_results")


def rodar(estrategia, tf, inicio, fim):
    cmd = [FREQTRADE, "backtesting", "-c", CONFIG, "--userdir", "user_data", "-s", estrategia,
           "--timeframe", tf, "--timerange", f"{inicio}-{fim}", "--cache", "none",
           "--export", "trades"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{estrategia} {inicio}-{fim} falhou:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    stats = load_backtest_stats(RESULTADOS / get_latest_backtest_filename(RESULTADOS))
    s = stats["strategy"][estrategia]
    return {
        "Resultado": s["profit_total"] * 100,
        "Pior queda": -s["max_drawdown_account"] * 100,
        "Profit factor": s.get("profit_factor", float("nan")),
        "Trades": s["total_trades"],
        "Acerto": s["wins"] / s["total_trades"] * 100 if s["total_trades"] else float("nan"),
    }


def comprar_e_segurar(inicio, fim, taxa=0.001):
    """1/3 em cada moeda no primeiro dia, vende no último. Inclui taxa de compra e venda."""
    ini, fi = pd.Timestamp(inicio, tz="UTC"), pd.Timestamp(fim, tz="UTC")
    curvas = []
    for par in PARES:
        d = pd.read_feather(f"user_data/data/{EXCHANGE}/{par.replace('/', '_')}-1d.feather").set_index("date")["close"]
        d = d[(d.index >= ini) & (d.index <= fi)]
        curvas.append(d / d.iloc[0] * (1 - taxa))
    carteira = pd.concat(curvas, axis=1).ffill().mean(axis=1) * (1 - taxa)
    queda = (carteira / carteira.cummax() - 1).min() * 100
    return {"Resultado": (carteira.iloc[-1] - 1) * 100, "Pior queda": queda,
            "Profit factor": float("nan"), "Trades": 3, "Acerto": float("nan")}


def main():
    linhas = []
    for periodo, (ini, fim) in PERIODOS.items():
        linhas.append({"Período": periodo, "Estratégia": "Comprar e segurar (referência)", **comprar_e_segurar(ini, fim)})
        for est, tf in ESTRATEGIAS.items():
            print(f"{periodo} {est}...", flush=True)
            linhas.append({"Período": periodo, "Estratégia": f"{est} ({tf})", **rodar(est, tf, ini, fim)})
    df = pd.DataFrame(linhas)
    fmt = df.copy()
    for c in ["Resultado", "Pior queda", "Acerto"]:
        fmt[c] = df[c].map(lambda v: "—" if pd.isna(v) else f"{v:+.1f}%" if c != "Acerto" else f"{v:.0f}%")
    fmt["Profit factor"] = df["Profit factor"].map(lambda v: "—" if pd.isna(v) else f"{v:.2f}")
    print(fmt.to_string(index=False))
    Path("docs").mkdir(exist_ok=True)
    tabela = fmt.to_markdown(index=False)
    Path("docs/RESULTADOS-ESTRATEGIAS.md").write_text(
        "# Resultados (gerado por scripts/comparar_estrategias.py)\n\n"
        "Binance.US, BTC/ETH/SOL, 100 USDT fictícios divididos em 3, taxa 0,1%.\n"
        "Parâmetros de livro, sem otimização. Pior queda = maior queda da conta do pico ao fundo.\n\n"
        + tabela + "\n")


if __name__ == "__main__":
    main()
