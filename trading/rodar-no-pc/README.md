# Rodar o bot no seu PC (dry-run, dinheiro fictício)

O que vai rodar: o freqtrade com a estratégia **Donchian 20/10** (candle diário) nas **10 moedas de maior volume**, com **1.000 USDT fictícios**.
- Avisos e comandos pelo **Telegram**.
- Painel web só no seu PC.
- **Nenhuma chave de corretora. Nenhum dinheiro real.**

> Por que dry-run: o Donchian foi o melhor nos testes, mas ainda é "inconclusivo" no teste contra sorte (`docs/TESTE-CONTRA-SORTE.md`). Só o teste para a frente, com preço ao vivo e sem mexer nas regras, confirma ou derruba.

---

## Passo 1: instalar o Docker Desktop (uma vez)

1. Baixe em https://www.docker.com/products/docker-desktop/ (Windows ou Mac) e instale.
2. No Windows, se ele pedir para ativar o **WSL 2**, aceite e reinicie.
3. Abra o Docker Desktop e espere aparecer "Engine running".

## Passo 2: baixar o projeto

Opção A, com Git (recomendado):
```bash
git clone -b claude/elegant-wright-a06m9l https://github.com/olucasmicael/olucasmicael.git
```
```bash
cd olucasmicael/trading/rodar-no-pc
```
Opção B: no GitHub, troque para a branch `claude/elegant-wright-a06m9l`, clique em **Code → Download ZIP**, descompacte e abra a pasta `trading/rodar-no-pc` no terminal (PowerShell no Windows).

## Passo 3: criar o bot do Telegram (uma vez)

1. No Telegram, abra o **@BotFather** (oficial, com selo azul) e mande `/newbot`.
2. Escolha um nome e um usuário terminado em `bot`. Ele te dá um **token** (algo como `123456:ABC...`). **Esse token é uma senha: não mande para ninguém nem cole em chat.**
3. Abra o seu bot novo e mande qualquer mensagem, por exemplo "oi".
4. Para descobrir o seu **chat_id**, abra no **seu** navegador (troque TOKEN pelo seu):
   `https://api.telegram.org/botTOKEN/getUpdates`
   Procure `"chat":{"id":` e copie o número.

## Passo 4: criar o arquivo `.env` com os segredos

Na pasta `rodar-no-pc`, copie `.env.example` para `.env` e preencha:
- token e chat_id do Telegram;
- usuário e senha do painel, mais dois segredos longos.

Para gerar segredos aleatórios, rode no terminal:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```
O `.env` já está no `.gitignore`: ele **não sobe para o GitHub**.

## Passo 5: ligar o bot

```bash
docker compose up -d
```
```bash
docker compose logs -f
```
No log deve aparecer `Bot started` e, no Telegram, uma mensagem de início. Para sair do log: `Ctrl+C` (o bot continua rodando).

## Passo 6: usar no dia a dia

No Telegram:

| Comando | O que mostra |
|---|---|
| `/status` | Operações abertas |
| `/profit` | Lucro ou prejuízo acumulado (fictício) |
| `/daily` | Resultado por dia |
| `/performance` | Resultado por moeda |
| `/balance` | Saldo fictício |
| `/help` | Todos os comandos |

> ⚠️ O Telegram também aceita `/forceexit` e `/forcebuy`. **Não use.** O teste só vale se ninguém mexer nas regras.

**Painel web:** http://127.0.0.1:8080, com o usuário e a senha do `.env`. Se a página vier vazia, instale o painel uma vez com:
```bash
docker compose run --rm freqtrade install-ui
```

**Desligar:**
```bash
docker compose down
```

**O PC precisa ficar ligado.** A estratégia decide uma vez por dia, depois do fechamento do candle às 21h de Brasília (00:00 UTC). Desative a suspensão automática do PC ou, mais adiante, use uma VPS.

## Passo 7: atualizar a lista de moedas (todo 1º de janeiro)

É a mesma regra do teste sem viés: as 10 de maior volume nos 30 dias anteriores.
```bash
docker compose run --rm --entrypoint python freqtrade scripts/atualizar_top10.py --gravar user_data/config.donchian.json
```
```bash
docker compose restart
```

## Passo 8: acompanhar se está batendo com o teste (toda semana)

Anote no `docs/DIARIO-DRYRUN.md`:
1. `/profit` e `/performance`.
2. Comparação com "comprar e segurar" as mesmas moedas no período.
3. Erros no log: `docker compose logs --since 168h | findstr ERROR` no Windows ou `| grep ERROR` no Mac.

**Critério para considerar dinheiro real (só depois de no mínimo 8 a 12 semanas):**
- O comportamento bate com o backtest: perde pouco nas quedas e acompanha nas altas.
- Nenhum erro técnico sem explicação.
- Todos os itens do checklist do `README.md` principal, inclusive chave **sem saque** e conversa com contador sobre impostos.

---

## Fase 2 (opcional): OpenBot como analista

O OpenBot é a alternativa grátis e open source ao Grok Bot. Ele **não substitui o freqtrade**. Ele funciona como um "colega" que lê os resultados e conversa com você.

Quando o dry-run estiver rodando estável:
1. Instale o app desktop do OpenBot ([github.com/CopilotKit/OpenBot](https://github.com/CopilotKit/OpenBot)). A licença local é grátis para uso pessoal, mas você **paga a chave do modelo de IA** que escolher.
2. Crie um bot "Analista" com esta regra no perfil:
   > Você só LÊ dados do freqtrade em http://host.docker.internal:8080/api/v1 (endpoints GET: status, profit, daily, performance, trades). Nunca chame endpoints que criam, alteram ou encerram operações. Toda segunda-feira, escreva um resumo da semana comparando com "comprar e segurar", com números e fonte. Marque UNKNOWN quando não tiver o dado.
3. Deixe **"Ask first"** ligado para qualquer ação que não seja leitura.
4. **Nunca** coloque chave de corretora ou carteira no OpenBot.

## Problemas comuns

| Sintoma | Solução |
|---|---|
| `Configuration error: '' is too short` | Falta preencher o `.env` (é proposital: sem senha o bot não liga) |
| Telegram não responde | Confira token e chat_id. Mande `/start` para o seu bot |
| `Could not load markets` | Internet caiu ou a Binance está fora. Ele tenta de novo sozinho |
| Nenhuma operação por dias | Normal: o Donchian só compra quando o preço rompe a máxima de 20 dias |
