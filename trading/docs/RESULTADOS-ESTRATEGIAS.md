# Resultados (gerado por scripts/comparar_estrategias.py)

Binance.US, BTC/ETH/SOL, 100 USDT fictícios divididos em 3, taxa 0,1%.
Parâmetros de livro, sem otimização. Pior queda = maior queda da conta do pico ao fundo.

| Período       | Estratégia                     | Resultado   | Pior queda   | Profit factor   |   Trades | Acerto   |
|:--------------|:-------------------------------|:------------|:-------------|:----------------|---------:|:---------|
| 2022–2024     | Comprar e segurar (referência) | +29.9%      | -77.0%       | —               |        3 | —        |
| 2022–2024     | ClassicaTendenciaSMA200 (1d)   | +208.5%     | -12.1%       | 3.95            |       34 | 32%      |
| 2022–2024     | ClassicaDonchian (1d)          | +84.2%      | -21.4%       | 1.77            |       52 | 35%      |
| 2022–2024     | ClassicaRSI2 (1d)              | -8.8%       | -18.9%       | 0.84            |       76 | 61%      |
| 2022–2024     | TendenciaPullback (1h)         | -19.1%      | -21.3%       | 0.55            |      293 | 65%      |
| 2025–nov/2026 | Comprar e segurar (referência) | -50.3%      | -63.4%       | —               |        3 | —        |
| 2025–nov/2026 | ClassicaTendenciaSMA200 (1d)   | -11.6%      | -18.5%       | 0.53            |       23 | 22%      |
| 2025–nov/2026 | ClassicaDonchian (1d)          | -23.0%      | -32.2%       | 0.57            |       34 | 35%      |
| 2025–nov/2026 | ClassicaRSI2 (1d)              | +11.8%      | -5.6%        | 1.73            |       41 | 66%      |
| 2025–nov/2026 | TendenciaPullback (1h)         | -6.0%       | -8.5%        | 0.71            |      152 | 71%      |

## Checagens feitas (01/12/2026)

1. **Olhar o futuro (lookahead):** `freqtrade lookahead-analysis` nas 3 clássicas, de 2022 a 2024. Resultado: `has_bias = No` em todas.
2. **Recálculo independente** da SMA200, só com pandas, sem freqtrade:
   - 2022–2024: **+163%** (freqtrade: +208%)
   - 2025–2026: **−11,2%** (freqtrade: −11,6%)

   A direção e a ordem de grandeza batem. A diferença vem de como o freqtrade redistribui o caixa parado entre as moedas.
3. ⚠️ **A "pior queda" do freqtrade subestima o risco.** Ela só conta operações fechadas. Medindo dia a dia, com as posições abertas, a SMA200 teve queda de **~−38%** em 2022–2024 (o freqtrade mostra −12%). Para decidir, use o número pior.

## Leitura honesta

- **Nenhuma estratégia passou na régua** (profit factor > 1,3 nos dois períodos):
  - Tendência (SMA200) e Donchian brilharam em 2022–2024 (alta forte do mercado) e perderam em 2025–2026.
  - RSI2 fez o contrário: perdeu em 2022–2024 e ganhou em 2025–2026.
- Cada uma funciona em um **tipo de mercado**. É sinal de que nenhuma é robusta sozinha.
- **O que todas fizeram bem:** perderam muito menos que comprar e segurar no período de queda (−50%) e evitaram o −77% de 2022.
- **Próximo teste (definido antes de olhar os números):**
  1. Combinar tendência e RSI2 como carteira de estratégias.
  2. Testar num histórico mais longo (BTC/ETH desde 2017) para pegar mais ciclos.
