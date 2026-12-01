# Teste contra sorte (Deflated Sharpe Ratio)

Tentativas consideradas: 20 (contagem com folga de tudo que testamos). Taxa 0,1%.

## BTC+ETH, jan/2018 a out/2026

Sharpe diário que a MELHOR de 20 tentativas teria só por sorte: 0.0232 (≈ 0.44 ao ano)

| Estratégia | Sharpe anual | Chance de Sharpe > 0 (PSR) | DSR (descontando tentativas) | Veredito |
|---|---|---|---|---|
| Tendência SMA200 | 0.75 | 0.99 | 0.82 | inconclusivo |
| Donchian 20/10 | 0.85 | 0.99 | 0.88 | inconclusivo |
| RSI(2) | 0.32 | 0.82 | 0.36 | provável sorte |
| Comprar e segurar | 0.59 | 0.96 | — | referência |
| Combinada | 0.71 | 0.98 | 0.78 | inconclusivo |

## Universo sem viés (top 10 por volume a cada ano), jan/2019 a out/2026

Sharpe diário que a MELHOR de 20 tentativas teria só por sorte: 0.0316 (≈ 0.60 ao ano)

| Estratégia | Sharpe anual | Chance de Sharpe > 0 (PSR) | DSR (descontando tentativas) | Veredito |
|---|---|---|---|---|
| Comprar e segurar | 0.77 | 0.98 | — | referência |
| Tendência SMA200 | 0.61 | 0.95 | 0.51 | inconclusivo |
| Donchian 20/10 | 1.03 | 1.00 | 0.88 | inconclusivo |
| RSI(2) | 0.25 | 0.76 | 0.16 | provável sorte |
| Combinada 50% SMA200 + 50% RSI(2) | 0.59 | 0.95 | 0.49 | provável sorte |
