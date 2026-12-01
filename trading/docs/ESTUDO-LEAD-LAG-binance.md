# Lead-lag 5 min (binance)

Período: 2025-11-01 a 2026-10-31. Custo ida e volta considerado: 0.2%.

## 1. Correlação: retorno do BTC agora vs. seguidor depois

| Seguidor | mesmo candle | +5 min | +10 min | +15 min |
|---|---|---|---|---|
| ETH | +0.879 | +0.002 | -0.004 | +0.000 |
| SOL | +0.827 | +0.008 | -0.008 | -0.000 |
| HYPE | +0.631 | -0.037 | -0.022 | +0.001 |

Além disso, o inverso (o seguidor puxando o BTC no candle seguinte):

- ETH → BTC +5 min: -0.002
- SOL → BTC +5 min: -0.002
- HYPE → BTC +5 min: -0.018

## 2. Saltos fortes do BTC (limiar da 1ª metade, testado na 2ª metade)

| Seguidor | Tipo | Eventos | Média +5 min | Média +15 min | Média +30 min | % de vezes que cobriria 0,2% (+15 min) |
|---|---|---|---|---|---|---|
| ETH | BTC subiu forte | 223 | -0.005% | +0.011% | +0.025% | 29% |
| ETH | BTC caiu forte | 182 | -0.003% | +0.031% | +0.026% | 26% |
| SOL | BTC subiu forte | 223 | -0.006% | +0.019% | +0.059% | 28% |
| SOL | BTC caiu forte | 182 | +0.011% | +0.071% | +0.108% | 30% |
| HYPE | BTC subiu forte | 75 | -0.039% | +0.077% | +0.207% | 28% |
| HYPE | BTC caiu forte | 64 | +0.045% | +0.160% | +0.239% | 28% |
