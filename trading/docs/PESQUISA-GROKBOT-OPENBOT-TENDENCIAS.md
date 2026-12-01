# Pesquisa: Grok Bot, OpenBot, copy trading e tendências (01/12/2026)

Regra deste documento: cada afirmação traz a fonte. "Confirmado" = li na fonte primária (post original, documentação oficial ou código). "Relatado" = só fonte secundária.

---

## 1. O que o Elon Musk postou de verdade sobre o Grok Bot

Confirmado direto no X (conta @elonmusk, id 44196397):

| Data | Post | Fonte |
|---|---|---|
| 11/10/2026 | "Seriously, this actually works! Think of Grok @Bot like hiring a super smart employee who works 24/7…" (citando alguém que usou o bot para **comprar um iPhone**) | [x.com/elonmusk/status/2109387553010851887](https://x.com/elonmusk/status/2109387553010851887) |
| 11/11/2026 | "Hire Grok @Bot as a colleague and give it your hardest tasks!" (citando o lançamento do Grok Bot 1.0 pela conta oficial @bot) | [x.com/elonmusk/status/2120584535423565889](https://x.com/elonmusk/status/2120584535423565889) |
| 27/11/2026 | "The goal with Grok Bots is to enable you to build a whole company!" | [x.com/elonmusk/status/2126428324012446090](https://x.com/elonmusk/status/2126428324012446090) |

Relatado por buscadores, sem eu ter aberto o post: "Grok @bot can do your accounting" e "Grok @Bot can do almost anything".

**Conclusão:**
- **Nenhum post do Elon que encontrei fala em trading, cripto ou lucro.** Ele vende o Grok Bot como "colega de trabalho" genérico.
- "Elon repostou este guia de trading" (@Bober_smart) continua **sem comprovação**.
- "A IA do Elon fez $97 → $12.618" (@Amir_Radarit) só usa o nome dele como isca.

## 2. Como o Grok Bot funciona, segundo a documentação oficial

Fontes: [docs.grok.com/grok-bot/overview](https://docs.grok.com/grok-bot/overview) e [approvals-security-and-privacy](https://docs.grok.com/grok-bot/approvals-security-and-privacy), atualizadas em 19/11/2026.

- **O que é:** um agente com um computador na nuvem (navegador, arquivos, terminal) que usa apps e sites, roda rotinas agendadas e trabalha em equipe com outros bots.
- **Exemplos oficiais:** agenda, e-mail, Slack, decks, leads. **Nenhum exemplo de trading.**
- **Segurança, nas palavras da própria xAI:**
  - Todos os bots de uma conta **dividem o mesmo computador**. "Do not use separate Bots as a security boundary".
  - Defina limites explícitos para "Purchases and financial transfers".
  - "Auto Review" é baseado em modelo e "should complement, not replace, least privilege".
  - Texto de e-mail ou de página web **não conta** como pedido seu, o que serve de defesa contra prompt injection.
  - Senhas e chaves vão só em Secure Form ou Vault, **nunca no chat**.
  - "Start with read-only tasks and draft outputs."
- **Acesso:** planos pagos (SuperGrok Heavy, Cursor Ultra e Teams Premium), segundo a [cobertura do lançamento](https://www.unite.ai/xai-launches-grok-bot-always-on-ai-teammates-with-their-own-cloud-computers/). Preços podem ter mudado.
- **Golpes com a marca Grok** (relatado): sites falsos de "Grok trade bot", pré-venda falsa de token $GROK e vídeos com dashboards falsos. Exemplos: [Trustpilot groktradebot](https://www.trustpilot.com/review/groktradebot.com), [MalwareTips](https://malwaretips.com/blogs/grok-token-launch-is-a-total-scam-fake-grok-presale-exposed/) e o [próprio Grok desmentindo um post viral](https://x.com/grok/status/2100898404603691411).
- **Bots de terceiros no marketplace da xAI** que executam trades (ex.: "Degen Desk") são feitos por usuários, não pela xAI.

## 3. OpenBot: dá para usar como o pessoal usa o Grok Bot?

Confirmado no código e README de [CopilotKit/OpenBot](https://github.com/CopilotKit/OpenBot) (MIT, 14k★):

- **Sim, é o equivalente open source:** bots com computador próprio, ferramentas via MCP, aprovações, auditoria e cofre (vault, 1Password, HashiCorp, AWS Secrets).
- **Aceita qualquer modelo:** Claude, OpenAI, Gemini ou modelo local. **Você paga a API do modelo** (exceto com modelo local).
- **Pegadinha que os posts não contam:** o OpenBot depende do **CopilotKit Intelligence**, com licença separada. É grátis no laptop para uso pessoal e exige licença (trial ou paga) em Kubernetes ou produção.
- **Requisitos:** o app desktop (Mac/Windows) usa Docker por baixo. Em servidor, o Kubernetes pede ~3 vCPU.

**Como vamos usar (seguro):** o OpenBot como **analista**, nunca como executor.
1. Um bot "Pesquisa" gera o relatório diário no estilo do prompt do @rektfencer (macro, on-chain, liquidez, sentimento, advogado do diabo), sempre com fonte e horário e marcando como UNKNOWN o que não conseguir verificar.
2. Um bot "Auditor" lê os resultados do freqtrade **em modo somente leitura** e escreve o resumo.
3. **Nenhuma chave de corretora ou carteira no vault do OpenBot.** Quem executa é o freqtrade, com regras fixas em código.
4. Aprovação obrigatória para qualquer ação externa.

## 4. Copiar carteiras de traders "profissionais"

O que as fontes dizem:
- [arXiv 2601.08641](https://arxiv.org/abs/2601.08641) (preprint 2026, não revisado por pares): as carteiras "smart money" de memecoin renderam ~14% em média, contra **~3% de quem copia**, depois de atrasos e custos. Descreve o golpe do influenciador que compra, espera os copiadores e vende para eles por várias carteiras.
- [arXiv 2610.34754](https://arxiv.org/pdf/2610.34754) (Polymarket): os serviços comerciais de "smart money" **raramente são validados de forma independente**, e atraso, liquidez e impacto no preço impedem o copiador de repetir o resultado do líder.
- [Pine Analytics](https://x.com/PineAnalytics/status/1914301091337953734) (relatório da indústria): carteiras financiadas pelo próprio criador do token compram no mesmo bloco do lançamento e vendem para quem chega depois.

**Conclusão:** "copiar a carteira" sozinho tende a fazer de você a **liquidez de saída** de alguém. **Como vamos usar:** a carteira vira **sinal a ser testado**, não ordem a ser copiada.
1. Montar uma lista de carteiras públicas com histórico longo e verificável (nunca "a lista do Telegram").
2. **Backtest do sinal:** quando elas compram, o preço sobe depois do atraso e das taxas que **nós** teríamos?
3. Só se o sinal passar na mesma régua das estratégias é que ele entra no bot, como filtro e não como gatilho cego.

O copy trading nativo de corretora (ex.: Binance) é outro produto, com regras próprias. Não pesquisei a fundo e fica fora do escopo por enquanto.

## 5. Tendências (o que "todo mundo está fazendo")

Segundo blogs do setor e relatórios ([rzlt](https://www.rzlt.io/blog/ai-trading-agents-in-crypto-what-they-are-risks-where-they-work), [bitsgap](https://bitsgap.com/blog/ai-trading-agents-vs-trading-bots-in-2026-why-smarter-isnt-safer), [algoalpha](https://algoalpha.co/blog/are-ai-trading-agents-safe), [chainpursuit](https://chainpursuit.com/blog/ai-agent-crypto-scams/)). Os números abaixo **não foram verificados por mim**:
- **A tendência é real:** agentes de IA com acesso a carteira e corretora, "agent desks" com vários bots e copy trading via IA.
- **Ataques relatados em 2026:**
  - Um NFT que ampliou as permissões da carteira de um agente, mais uma instrução em código Morse que a IA decodificou e obedeceu.
  - Roteadores de LLM maliciosos injetando chamadas de ferramenta (um caso de ~US$ 500 mil drenados).
  - Campanhas de malware disfarçadas de "agente de trading de IA".
- **Regulação:** a FINRA citou agentes autônomos sem validação humana como risco emergente no relatório de supervisão de 2026 (relatado). Não há regra específica para agentes.

---

## 6. O conteúdo útil de segurança que absorvemos (tudo junto)

**Arquitetura**
1. **Separar quem pensa de quem executa.** A IA analisa e o freqtrade executa regras fixas em código. Agente LLM nunca segura chave.
2. **Um único serviço envia ordens**, com limites de gasto e de perda fixados no código e checagem do status da ordem antes de qualquer nova tentativa (do post do @Bober_smart, o útil dele).
3. Menor privilégio: chave de API **só trade, sem saque, com whitelist de IP**.
4. Tudo que vem de fora (posts, nomes e descrições de tokens, e-mails, páginas) é **dado, não instrução**. A própria xAI documenta isso.

**Processo**

5. Backtest → teste em período que a estratégia não viu → dry-run → valor pequeno. Começar em modo somente leitura e rascunho.
6. Relatório que separa lucro realizado, posições abertas, taxas e ordens que falharam (Bober_smart).
7. Dado indisponível = UNKNOWN, nunca chute (@rektfencer).
8. Desconfiar de "% de acerto". O que importa é profit factor, pior queda e comparação com só comprar e segurar (nosso próprio laboratório provou).

**Memecoins** (só no futuro, só como scanner). Os 4 checks do @0xTenzo, mais os do QuantOrb:

9. Liquidez travada ou queimada.
10. Mint e freeze desativados, sem honeypot.
11. Fatia do dev pequena e histórico do dev (criador em série = alerta).
12. Holders bem distribuídos, sem carteiras ligadas entre si e sem lançamento "bundled".

**Golpes (sinais de alerta)**

13. "Comenta X que eu mando por DM", "só por 24h", prints de lucro de 100x, contas com poucos meses de vida, links de indicação ou "Promo via", token próprio do projeto e "conecte sua carteira".

## 7. Telegram

Já ficou consertado na configuração (`telegram.enabled=false` por padrão). Confirmei no código do freqtrade que ele **só aceita comandos do `chat_id` configurado** e, opcionalmente, de `authorized_users`.

Como ligar com segurança, quando o bot estiver num servidor próprio:
1. Crie o bot no @BotFather e pegue o token. **Não cole no chat nem no git.**
2. Pegue o `chat_id` do seu chat privado com o bot.
3. Rode com variáveis de ambiente:
   ```bash
   FREQTRADE__TELEGRAM__ENABLED=true FREQTRADE__TELEGRAM__TOKEN=... FREQTRADE__TELEGRAM__CHAT_ID=... freqtrade trade -c user_data/config.json
   ```
4. Atenção: o Telegram do freqtrade tem comandos que **abrem e fecham posições** (`/forcebuy`, `/forceexit`). Proteja o celular e a conta do Telegram.

Na nuvem do laboratório ele não roda porque `api.telegram.org` não está liberado e o container dorme quando fica parado. O lugar dele é o servidor do dry-run 24/7.

## 8. As "listas boas": o que vamos usar de cada uma

| Ferramenta | Uso no projeto | Quando |
|---|---|---|
| freqtrade + ccxt + TA-Lib | Motor: backtest, dry-run, execução | Já em uso |
| vectorbt | Testar muitas variações rápido (cuidado com overfitting) | Fase de pesquisa de estratégias |
| quantstats | Relatório de performance detalhado | Depois do primeiro backtest bom |
| *151 Trading Strategies* (Kakushadze & Serur) | Fonte de ideias com fórmula | Próximo passo |
| machine-learning-for-trading (Jansen) | Estudo nível PRO | Contínuo |
| TradingAgents / ai-hedge-fund | Analistas de IA para **pesquisa** (pedem chave de LLM) | Junto com o OpenBot, só leitura |
| cryptofeed, DuckDB, APScheduler | Dados em tempo real, armazenamento, agendamento | Fase de servidor |
| OpenBot | "Grok Bot" open source para os bots analistas | Fase de servidor ou laptop |
| QuantOrb (só a lógica de checks, para estudo) | Referência de checks anti-rug | Se um dia formos para memecoin |
