# Auditoria geral: o que checamos, falhas encontradas e melhorias (01/12/2026)

## 1. Carteiras de traders famosos

### Orangie (memecoin, Solana)
- Carteira **atribuída pelo Solana Tracker**, não confirmada por ele: `DuQabFqdC9eeBULVa7TTdZYxe8vK8ct5DZr4Xcf7docy` ([página](https://www.solanatracker.io/wallet/DuQabFqdC9eeBULVa7TTdZYxe8vK8ct5DZr4Xcf7docy)). As fontes dizem que ele **troca de carteira**.
- Números lidos em 01/12/2026: lucro total +US$ 367 mil, 55% de acerto, **8.123 operações**, 707 tokens e saldo atual de US$ 899.
- **Leitura:**
  - Um dos traders de memecoin mais famosos fez, em média, **~US$ 45 por operação**, operando em tempo integral com ferramentas rápidas (Axiom, terminal).
  - Quem copia chega depois: o preço já subiu e a taxa é a mesma. O [estudo de copy trading](https://arxiv.org/abs/2601.08641) estima ~14% para o líder contra ~3% para o copiador.
  - **Não dá para validar copiando no passado** sem um histórico completo de swaps on-chain, o que exige uma API de dados da Solana.

### @rektfencer
- Não encontrei carteira pública dele.
- ⚠️ **Acusação pública:** em 09/10/2024 o investigador ZachXBT acusou a conta de operar **10+ contas**, postar conteúdo gerado por IA e lançar memecoins-golpe (ANALOS BALLZ, CATDOG). Também apontou um projeto anterior (Dropcoin) que caiu 84% em 1 dia ([Coin Edition](https://coinedition.com/crypto-detective-zachxbt-exposes-rekt-fencers-meme-coin-scam/)). São acusações, não condenação.
- **Nota revisada:** o *conteúdo* daquele post (prompt só de pesquisa, com UNKNOWN) continua útil, mas a **confiança no autor cai para 2/10**. Usamos a ideia e não seguimos a pessoa.

### Padrão geral (ZachXBT, 2025–2026)
- Redes de 10+ contas com personas de IA que farmam engajamento e depois promovem pump-and-dump ([Cointelegraph](https://cointelegraph.com/news/zachxbt-fake-war-posts-x-crypto-scam-network)).
- Vazamento com 200+ influenciadores pagos por post, menos de 5% sinalizando ([The Block](https://www.theblock.co/post/368956)).
- Muitos perfis da nossa lista original têm o mesmo cheiro: contas novas, texto de IA, "Promo via".

## 2. "Uma moeda puxa a outra" (lead-lag)

Detalhes em [`ESTUDO-LEAD-LAG-coinbase.md`](ESTUDO-LEAD-LAG-coinbase.md) e [`ESTUDO-LEAD-LAG-binance.md`](ESTUDO-LEAD-LAG-binance.md).
- No **mesmo** candle de 5 min, ETH, SOL e HYPE andam com o BTC (correlação de 0,53 a 0,87).
- No candle **seguinte**, a correlação é ~0,01. O efeito acaba antes de dar para reagir.
- Depois de saltos fortes do BTC (teste fora da amostra), o seguidor anda em média de 0,01% a 0,2% e **só ~30% das vezes cobriria a taxa** de 0,2%.
- **Conclusão:** esse "puxão" é disputado por robôs de alta frequência em milissegundos. **Não é vantagem para nós.**

## 3. Repositórios relevantes encontrados (GitHub, ordenados por estrelas, ativos em 2026)

| Repo | ★ | Para quê | Vale para nós? |
|---|---|---|---|
| freqtrade/freqtrade | 57k | Bot e backtest (já usamos) | ✅ base |
| nautechsystems/nautilus_trader | 32k | Motor profissional (Rust), eventos, nível institucional | Depois, se crescer |
| QuantConnect/Lean | 23k | Motor da QuantConnect | Alternativa |
| hummingbot/hummingbot | 21k | Market making e **arbitragem** entre corretoras e DEX | ⚠️ ver abaixo |
| jesse-ai/jesse | 9k | Bot em Python, simples | Alternativa ao freqtrade |
| wilsonfreitas/awesome-quant | 31k | Lista curada de bibliotecas quant | ✅ estudo |
| paperswithbacktest/awesome-systematic-trading | 16k | Lista curada com estratégias, livros e artigos | ✅ estudo |
| stefan-jansen/machine-learning-for-trading | 22k | Livro e código, nível PRO | ✅ estudo |
| OpenBB (agora em `openbq-org/OpenBB`, 76k) | — | Plataforma de dados | O nome da organização mudou; **confirmar no site oficial antes de usar** |

- **Arbitragem de verdade** (Hummingbot): precisa de capital nas duas pontas, latência baixa e taxas de nível maker. Para pouco capital, as taxas comem a margem. Fica para estudo.
- 🚩 **Bots de "copy trading Solana" no GitHub** (vários com 1 a 150★, criados em 2026): é o tipo de repositório mais usado para **roubar chave de carteira**. Não usar.

## 4. Contas no X: o que deu para confirmar

- ✅ **@lopezdeprado** (Marcos López de Prado, Cornell): referência em backtest e overfitting.
- ❌ @chanep (Ernest Chan): conta **suspensa**. Os livros dele continuam valendo.
- ❓ ZachXBT, Corey Hoffstein, Quantpedia: o leitor de API não encontrou os nomes que tentei. **Não confirmado.**
- @freqtrade no X está vazia. O canal oficial é GitHub e documentação.
- **Conclusão:** fonte confiável de trading sistemático publica **livro, artigo e código**, não thread.

## 5. Falhas encontradas no NOSSO trabalho, e o que foi feito

| # | Falha | Status |
|---|---|---|
| 1 | Dei nota aos posts sem checar o **histórico do autor** | ✅ Corrigido (rektfencer revisado). Regra nova: sempre pesquisar o autor |
| 2 | "Pior queda" do freqtrade só conta trades fechados (subestimava o risco) | ✅ Simulador próprio com queda dia a dia |
| 3 | **RSI(2) frágil:** +17% com dados Binance, −1% com Binance.US e −8,8% no freqtrade (2022–2024, com SOL) | ✅ Achado. Com BTC+ETH a combinada é estável (+85% contra +79%) |
| 4 | Simulador validado só na SMA200 | ✅ Agora comparado também RSI(2) e Donchian |
| 5 | **Viés de sobrevivência:** escolher BTC, ETH e SOL é saber hoje quem venceu | ⚠️ Aberto. Melhoria: testar num grupo maior (top 20 de cada ano) |
| 6 | **Testes múltiplos:** já testamos ~6 estratégias, e uma pode parecer boa por sorte | ⚠️ Mitigado com regras definidas antes dos testes. Melhoria: aplicar o *Deflated Sharpe Ratio* (López de Prado) |
| 7 | Taxa fixa de 0,1% e **nenhum slippage** | ⚠️ Aberto. Melhoria: rodar com 0,2% e 0,3% de custo para ver se aguenta |
| 8 | A combinada simulada rebalanceia todo mês, e dois bots no freqtrade não fazem isso sozinhos | ⚠️ Aberto. Precisa de script de rebalanceamento ou de aceitar a diferença |
| 9 | **Impostos no Brasil** não considerados | ⚠️ Aberto. As regras de cripto mudaram recentemente e precisam ser **verificadas com contador ou na Receita** |
| 10 | Dados de nov/2026 ainda não publicados no data.binance.vision | Info |
| 11 | HYPE com pouco histórico (Coinbase desde fev/2026, Binance desde set/2026) | Info: conclusões sobre HYPE são fracas |

## 6. Próximas melhorias (em ordem)

1. Teste de **custos maiores** (0,2% e 0,3%) na carteira combinada.
2. **Universo maior** contra o viés de sobrevivência.
3. **Deflated Sharpe** / probabilidade de overfitting.
4. Implementar a combinada no freqtrade (2 bots e rebalanceamento) e preparar o pacote de dry-run no PC.
5. Memecoin: só scanner em papel e só depois disso tudo. Para analisar carteiras como a do Orangie a fundo, precisaríamos de uma API de dados da Solana (ex.: Solana Tracker), que tem chave e custo.
