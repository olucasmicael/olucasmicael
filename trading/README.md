# Experimento de bot de trading (modo seguro)

Laboratório para testar estratégias de cripto **sem dinheiro real**.
Usa o [freqtrade](https://github.com/freqtrade/freqtrade) (open source, desde 2017).

> ⚠️ Nada aqui é recomendação de investimento. Backtest bom **não garante** lucro futuro.

## Regras do experimento

1. `dry_run: true` sempre. A configuração não tem chaves de API, então o bot **não consegue** operar de verdade.
2. Os dados são preços públicos de [data.binance.vision](https://data.binance.vision). Não precisa de conta.
3. Sem memecoins, sniper, alavancagem ou short nesta fase.
4. Nenhuma seed phrase ou chave privada de carteira entra neste projeto, nunca.

## Como rodar

```bash
python3 -m venv .venv && .venv/bin/pip install freqtrade
cd trading
../.venv/bin/python scripts/baixar_dados_binance.py --pares BTC/USDT ETH/USDT SOL/USDT --timeframe 1h --inicio 2022-01 --fim 2026-10
mkdir -p user_data/data/kraken && cp user_data/data/binance/*.feather user_data/data/kraken/
../.venv/bin/freqtrade backtesting -c user_data/config.kraken-backtest.json --userdir user_data -s TendenciaPullback --timerange 20220101-20241231
```

- `config.json`: configuração para a Binance. Use do Brasil.
- `config.kraken-backtest.json`: mesma coisa, mas carrega as regras de mercado da Kraken. Existe porque a API da Binance bloqueia servidores nos EUA, onde roda o ambiente na nuvem. Os preços continuam sendo da Binance e a taxa fica fixada em 0,1%.

## Método de validação

1. **Treino:** 2022–2024. A estratégia pode ser ajustada olhando esse período.
2. **Teste cego:** 2025–2026. Só é olhado depois de fechar a estratégia. Se ela só funciona no treino, é sorte ou "decoreba" do passado (overfitting).
3. **Dry-run ao vivo:** algumas semanas com preço real e dinheiro fictício.
4. Só depois, se tudo passar, um valor pequeno que se pode perder 100%.

## Resultados — `TendenciaPullback` (1h, BTC/ETH/SOL, carteira fictícia de 100 USDT)

| Período | Resultado | Acerto | Pior queda | Profit factor | Mercado no período |
|---|---|---|---|---|---|
| 2022–2024 (treino) | **−18,4%** | 67% | −21,5% | 0,54 | +55% |
| 2025–out/2026 (teste) | **−2,6%** | 67% | −9,2% | 0,84 | −34% |

**Conclusão: reprovada.** Ela acerta 2 de cada 3 operações e mesmo assim perde, porque os ganhos são pequenos (~+0,3%) e os stops são grandes (−5%). Profit factor abaixo de 1 = perde mais do que ganha.

## Diferenças entre dry-run e real (o que a simulação não pega)

- No real, a ordem pode ser preenchida a preço pior (slippage), principalmente com pouca liquidez.
- A ordem pode não ser executada, ou ser executada só em parte.
- A corretora pode cair, ter atraso ou mudar regras e taxas.
- Em dinheiro real, as emoções também atrapalham.

## Checklist antes de QUALQUER dinheiro real

- [ ] Passou no treino **e** no teste cego, com profit factor > 1,3 nos dois
- [ ] Ganhou do simples "comprar e segurar" ou tem queda bem menor que ele
- [ ] Pelo menos 4 semanas de dry-run ao vivo com resultado coerente com o backtest
- [ ] Chave de API **só com permissão de trade**, **sem saque**, com **whitelist de IP**
- [ ] Chave guardada como segredo do ambiente ou servidor, nunca no git e nunca no chat
- [ ] Valor inicial que pode ser perdido inteiro sem afetar contas do mês
- [ ] Stop global: se cair X%, o bot desliga sozinho
