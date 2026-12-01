# Experimento de bot de trading (modo seguro)

> **Continuando em outro chat?** Comece por [`CONTINUAR-NO-PC.md`](CONTINUAR-NO-PC.md).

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
# Na nuvem do laboratório (servidor nos EUA): dados e regras da Binance.US
../.venv/bin/freqtrade download-data -c user_data/config.lab.json --userdir user_data --timeframes 1h 4h 1d --timerange 20220101- --data-format-ohlcv feather
../.venv/bin/python scripts/conferir_dados.py   # confere com Coinbase e CoinGecko
../.venv/bin/freqtrade backtesting -c user_data/config.lab.json --userdir user_data -s TendenciaPullback --timerange 20220101-20241231
```

- `config.lab.json`: **laboratório na nuvem**. Usa a Binance.US, porque a Binance global bloqueia servidores nos EUA.
- `config.json`: a mesma configuração apontando para a **Binance global**, para rodar do Brasil (a Binance.US só aceita residentes dos EUA).
- `scripts/baixar_dados_binance.py`: alternativa que baixa o histórico da Binance global em data.binance.vision.
- Atrás de proxy (como na nuvem): `export SSL_CERT_FILE=<ca-bundle>`. O `aiohttp_trust_env` já está ligado na configuração.

## Rodar no seu PC (dry-run com Telegram)

Passo a passo em [`rodar-no-pc/README.md`](rodar-no-pc/README.md). Estratégia atual: **Donchian 20/10** nas 10 moedas de maior volume. Lista de observação de blue chips: `python scripts/watchlist_bluechips.py` (gera `docs/WATCHLIST-BLUECHIPS.md`).

## Método de validação

1. **Treino:** 2022–2024. A estratégia pode ser ajustada olhando esse período.
2. **Teste cego:** 2025–2026. Só é olhado depois de fechar a estratégia. Se ela só funciona no treino, é sorte ou "decoreba" do passado (overfitting).
3. **Dry-run ao vivo:** algumas semanas com preço real e dinheiro fictício.
4. Só depois, se tudo passar, um valor pequeno que se pode perder 100%.

## Resultados — `TendenciaPullback` (1h, BTC/ETH/SOL, carteira fictícia de 100 USDT)

Dados Binance.US. A rodada anterior, com dados da Binance global, deu −18,4% e −2,6%, praticamente igual.

| Período | Resultado | Acerto | Pior queda | Profit factor | Mercado no período |
|---|---|---|---|---|---|
| 2022–2024 (treino) | **−19,1%** | ~67% | −21,3% | 0,55 | +55% |
| 2025–nov/2026 (teste) | **−6,0%** | ~67% | −8,5% | 0,71 | −50% |

**Conclusão: reprovada.** Ela acerta 2 de cada 3 operações e mesmo assim perde, porque os ganhos são pequenos (~+0,3%) e os stops são grandes (−5%). Profit factor abaixo de 1 = perde mais do que ganha.

## Estratégias clássicas (2º teste)

Veja [`docs/RESULTADOS-ESTRATEGIAS.md`](docs/RESULTADOS-ESTRATEGIAS.md). Nenhuma passou nos dois períodos. A tendência (SMA200) ganhou muito em 2022–2024 e perdeu em 2025–2026. A RSI2 fez o contrário. Rode de novo com `python scripts/comparar_estrategias.py`.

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

## Leitura obrigatória

- [`docs/ANALISE-POSTS-E-REPOS.md`](docs/ANALISE-POSTS-E-REPOS.md): auditoria dos posts e repositórios, notas dos criadores e o caminho para o nível PRO.
- [`docs/PESQUISA-GROKBOT-OPENBOT-TENDENCIAS.md`](docs/PESQUISA-GROKBOT-OPENBOT-TENDENCIAS.md): o que o Elon e a xAI disseram de fato, OpenBot, copy trading, tendências, segurança e Telegram.
- [`docs/AUDITORIA-E-MELHORIAS.md`](docs/AUDITORIA-E-MELHORIAS.md): carteiras de traders famosos, lead-lag, repositórios, falhas encontradas e próximas melhorias.
