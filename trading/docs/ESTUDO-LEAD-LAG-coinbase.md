# Lead-lag 5 min (coinbase)

Período: 2025-11-01 a 2026-11-01. Custo ida e volta considerado: 0.2%.

## 1. Correlação: retorno do BTC agora vs. seguidor depois

| Seguidor | mesmo candle | +5 min | +10 min | +15 min |
|---|---|---|---|---|
| ETH | +0.874 | +0.007 | -0.005 | +0.001 |
| SOL | +0.822 | +0.013 | -0.007 | +0.000 |
| HYPE | +0.530 | +0.016 | -0.009 | -0.011 |

Além disso, o inverso (o seguidor puxando o BTC no candle seguinte):

- ETH → BTC +5 min: +0.000
- SOL → BTC +5 min: -0.000
- HYPE → BTC +5 min: +0.014

## 2. Saltos fortes do BTC (limiar da 1ª metade, testado na 2ª metade)

| Seguidor | Tipo | Eventos | Média +5 min | Média +15 min | Média +30 min | % de vezes que cobriria 0,2% (+15 min) |
|---|---|---|---|---|---|---|
| ETH | BTC subiu forte | 227 | -0.010% | +0.018% | +0.031% | 29% |
| ETH | BTC caiu forte | 178 | -0.025% | -0.005% | -0.025% | 28% |
| SOL | BTC subiu forte | 227 | +0.007% | +0.038% | +0.085% | 30% |
| SOL | BTC caiu forte | 178 | -0.010% | +0.030% | +0.046% | 34% |
| HYPE | BTC subiu forte | 149 | +0.012% | -0.001% | +0.106% | 35% |
| HYPE | BTC caiu forte | 133 | +0.024% | +0.108% | +0.167% | 29% |
