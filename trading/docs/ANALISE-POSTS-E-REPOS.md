# Análise dos posts, repositórios e criadores (01/12/2026)

Como foi feito:
- Li o texto completo dos 14 posts e dos artigos citados neles, via API pública de leitura do X.
- Puxei os metadados de todos os repositórios citados no GitHub.
- Li o código dos repositórios novos ou suspeitos (`git clone`, **sem executar nada**).

Nenhum link de carteira, Telegram ou DM foi aberto.

Limites: estrelas e datas são de hoje e mudam. "Não verificado" quer dizer que não encontrei prova, não que seja falso.

---

## 1. Repositórios citados

### ✅ Consolidados (anos de histórico, mantidos, licença aberta)

| Repo | ★ | Desde | Para que serve para nós |
|---|---|---|---|
| freqtrade/freqtrade | 57k | 2017 | **Motor do laboratório.** Backtest, dry-run, execução |
| ccxt/ccxt | 45k | 2017 | API única para 100+ corretoras (o freqtrade usa por baixo) |
| microsoft/qlib | 51k | 2020 | Pesquisa quant com IA (mais voltado a ações) |
| stefan-jansen/machine-learning-for-trading | 22k | 2018 | Código do livro do Stefan Jansen. **Material de estudo nível PRO** |
| polakowo/vectorbt | 10k | 2017 | Testar milhares de variações rápido |
| kernc/backtesting.py | 9k | 2019 | Backtest simples (AGPL) |
| TA-Lib/ta-lib-python | 12k | 2012 | Indicadores técnicos (já usado na estratégia) |
| ranaroussi/quantstats | 8k | 2019 | Relatórios de performance |
| ranaroussi/yfinance | 26k | 2017 | Dados do Yahoo (ações). Não oficial |
| bmoscon/cryptofeed | 3k | 2017 | Dados em tempo real via websocket |
| duckdb, apscheduler, lightweight-charts, skfolio, ArcticDB | — | 2016–2023 | Infraestrutura geral, todos legítimos |
| goldmansachs/gs-quant | 15k | 2018 | Oficial do Goldman, mas depende de acesso à plataforma deles |

### ⚠️ Reais, mas descritos com exagero nos posts

| Repo | Fato | O que o post disse |
|---|---|---|
| janestreet/agent_skills | Oficial da Jane Street, criado em nov/2026. Tem **uma única skill: um tutor socrático**. Nada de trading | "as skills que a Jane Street usa no dia a dia", numa lista de "money printer" |
| TauricResearch/TradingAgents (124k★), virattt/ai-hedge-fund (65k★), HKUDS/AI-Trader, Vibe-Trading | Frameworks de pesquisa com agentes LLM. O próprio título do TradingAgents fala em *research* | "vai transformar seu agente em máquina de imprimir dinheiro" |
| FinGPT, FinRL, FinRobot, ElegantRL, TensorTrade | Projetos acadêmicos e de pesquisa | Apresentados como "cérebro" pronto para operar |
| shiyu-coder/Kronos | Modelo de previsão de candles (pesquisa) | Sem ressalva nenhuma |
| CopilotKit/OpenBot (14k★, MIT, ago/2026) | Plataforma de "colegas de IA" auto-hospedável. **Não é bot de trading** | "melhor alternativa ao Grok Bot" (marketing, mas honesto no escopo) |

### 🚩 Problemáticos

**QuantumOrb/QuantOrb** (post do Dan1ro0), 440★, criado em out/2026
- Li o código: é um **scanner de holders de memecoins**. Não compra, não vende e não "aprende". O post vende "um algoritmo de trading auto-aprendiz, +$16.942 em 30 dias", que **não está no repositório**.
- O post diz "open source", mas a licença é "**All rights reserved**". Você só pode ler e rodar os testes.
- **Conflito de interesse:** o projeto tem **token próprio lançado na pump.fun**, e o README traz o endereço do contrato. Quem promove o scanner ganha se você comprar o token.
- O código em si parece inofensivo (sem dependências, não pede chave, só lê dados públicos). Não é malware, é marketing.

**sopersone/cabbage-trading-machine** (repo do autor do post da "biblioteca de bots"), 282★
- É uma **cópia renomeada** do projeto real `investing-algorithm-framework` (do autor MDUYN), num único commit de 1.419 arquivos. Ela credita o original (`UPSTREAM-README.md`, `AUTHORS.md`).
- Procurei padrões típicos de malware (`exec`/`eval`, base64, downloads escondidos, executáveis): **não encontrei nada suspeito no wrapper `cabbage/`**. Não auditei os 1.400 arquivos linha a linha.
- **Recomendação:** se quiserem esse framework, usem o original, nunca a cópia.

---

## 2. O que a realidade do nosso laboratório já mostrou

- **"75% de acerto" não significa lucro.** Nossa estratégia de exemplo acertou 67% das operações e **perdeu −19%** de 2022 a 2024, enquanto o mercado subiu +55%. Ganhos pequenos e stops grandes destroem a conta.
- Os dados públicos batem entre fontes. Binance.US, Binance global, Coinbase e CoinGecko diferem ~0,07% no dia típico (`scripts/conferir_dados.py`). Os poucos picos eram falhas da fonte de referência, não do laboratório.

---

## 3. Notas dos criadores de conteúdo (0 a 10)

Critérios, com o mesmo peso:
1. **Verificável:** os números têm prova?
2. **Honesto sobre risco:** fala de perdas, paper trade, stop?
3. **Sem conflito de interesse:** afiliado, token próprio ou post pago?
4. **Correto tecnicamente:** o que ensina funciona?
5. **Útil:** dá para aproveitar algo?

| Nota | Criador | Justificativa |
|---|---|---|
| **7 → 3** | @rektfencer | **Revisado em 01/12:** o *conteúdo* do post é bom (prompt só de pesquisa, "Never execute trades", UNKNOWN), mas o autor foi acusado publicamente pelo ZachXBT (out/2024) de operar 10+ contas e lançar memecoins-golpe. Usar a ideia, não seguir a pessoa. Ver `AUDITORIA-E-MELHORIAS.md` |
| **7** | @0penBot | Conta oficial de projeto real (CopilotKit, MIT, 14k★). Promete o que o produto faz. **Para trading a relevância é zero**: não é bot de trading |
| **6** | @sopersone | Mostra o bot perdedor, manda fazer paper trade antes e cita um livro real e gratuito (*151 Trading Strategies*, Kakushadze & Serur, 2018). Perde pontos por vender "+133% / 75% de acerto" sem comparar com só comprar e segurar, pelo link de promoção (celebex) e porque o repositório dele é só uma cópia renomeada |
| **5** | @ludoonchart | A lista de repositórios é boa e o artigo citado ensina boas práticas: travar o período de teste e usar um "risk gate". Perde pelo tom "f*cking dangerous / money printer" |
| **5** | @biektive | Lista correta e processo certo ("estratégia → backtest → paper → bot"). Perde por repetir o +133% e citar um artigo com link de indicação e "$36 → $3.125 numa noite" |
| **4** | @51bodila | Repositórios reais, mas descreve mal vários deles, sobretudo a "skill da Jane Street", que é um tutor. Tem link de indicação no perfil e promete "money printer" |
| **3** | @Dan1ro0 | A matemática do post (curva de produto constante, impacto de venda) é correta. Mas o lucro não é verificável, "open source" é falso pela licença, o repositório não faz o que o post diz, o projeto tem token próprio e o artigo citado usa links de afiliado |
| **3** | @0xTenzo | Os **4 checks anti-rug** são válidos (liquidez travada, quanto o dev tem, distribuição de holders, mint fechado) e ele mostra os stops. Mas "$75 → $8.439 num dia" é só print, numa conta de jul/2026 |
| **2** | @Bober_smart | "Elon repostou" **não foi comprovado** e os lucros ($8.700/semana e $48 → $14.120 numa noite) são só alegação. Manda "conectar endpoints da carteira" em agentes. Só se salva a lista de repositórios e uma ou outra dica de segurança |
| **2** | @Argona0x | Fora do tema. Cita um "paper da Anthropic de nov/2026" que **não consegui verificar**. Funil para curso e Telegram |
| **1** | @Amir_Radarit | Usa "a IA do Elon" como isca, um paper trade de 130x em memecoin (sem valor estatístico) e manda conectar a carteira. Conta pequena, post citado é promoção paga |
| **1** | @quantumaix8 | O perfil se declara "Paid RT / Influencer Marketing". "Prompt vazado" é caça-clique e o post nem traz o prompt. Fora do tema |
| **0** | @tec_sany | **Padrão de golpe:** "$68 → $750K", "comenta e me segue que eu mando por DM em 24h". Não interagir |

### Como os profissionais de verdade se comparam

O que separa esses posts do conteúdo profissional é que **o profissional publica o método e os fracassos, não o print do lucro**:
- **Freqtrade (docs oficiais):** insistem em dry-run, em desconfiar de backtest bom demais e em lookahead bias.
- **Kakushadze & Serur (*151 Trading Strategies*):** o livro **não tem nenhum backtest de propósito**. Os autores explicam que o mercado muda e estratégias param de funcionar.
- **Marcos López de Prado** (*Advances in Financial Machine Learning*, 2018) e **Bailey & López de Prado** (artigos sobre *Deflated Sharpe Ratio* e *Probability of Backtest Overfitting*): mostram que, testando muitas variações, uma delas vai parecer genial por puro acaso.
- **Ernest Chan** (*Quantitative Trading*, *Algorithmic Trading*): livros práticos sobre validar estratégias e dimensionar risco.
- **Stefan Jansen** (*Machine Learning for Algorithmic Trading*): o repositório 22k★ acima é o código do livro.

Nesse padrão, nenhum dos 13 criadores passaria de 7. A nota máxima vai para quem trata a IA como **analista cético** e não como impressora de dinheiro.

> **Correção de método (01/12):** a primeira versão dava nota só ao post, sem checar o histórico do autor. Isso foi corrigido. Veja [`AUDITORIA-E-MELHORIAS.md`](AUDITORIA-E-MELHORIAS.md).

---

## 4. Caminho para o nível PRO (o que vamos fazer)

1. **Método antes de estratégia:** treino / teste cego / dry-run (já montado).
2. **Estudar as fontes acima**, começando pelo freqtrade e pelo livro do Jansen. Do *151 Trading Strategies*, pegar 3 ideias simples para cripto.
3. **Testar cada ideia** com a mesma régua: profit factor > 1,3 nos dois períodos, ganhar de comprar e segurar ou cair bem menos que ele, e poucas variações testadas para não "achar sorte".
4. **IA como analista:** prompt estilo @rektfencer gerando relatório diário, sem acesso a chave nenhuma.
5. **Memecoin e sniper só depois**, e ainda assim primeiro no modo scanner (os 4 checks), nunca com carteira conectada a agente.
