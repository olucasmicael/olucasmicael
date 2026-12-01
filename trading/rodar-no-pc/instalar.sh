#!/usr/bin/env bash
# Instalador do bot em MODO SIMULADO (sem dinheiro real) para Mac/Linux.
# Uso: abra o Terminal nesta pasta e rode:  bash instalar.sh
set -euo pipefail
cd "$(dirname "$0")"
parar() { echo; echo "PAROU: $1"; exit 1; }
segredo() { openssl rand -hex 32; }

echo "=== Instalador do bot (modo SIMULADO, sem dinheiro real) ==="
command -v docker >/dev/null || parar "Docker Desktop nao instalado. Baixe em https://www.docker.com/products/docker-desktop/ , abra e rode de novo."
docker info >/dev/null 2>&1 || parar "Abra o Docker Desktop, espere 'Engine running' e rode de novo."
echo "[ok] Docker funcionando"

echo
echo "No Telegram: abra o @BotFather (selo azul), mande /newbot e copie o TOKEN que ele der."
read -r -p "Cole aqui o TOKEN e aperte Enter: " TOKEN
[[ "$TOKEN" =~ ^[0-9]+:[A-Za-z0-9_-]{30,}$ ]] || parar "Token nao parece valido."
ME=$(curl -fsS "https://api.telegram.org/bot$TOKEN/getMe") || parar "O Telegram recusou o token."
BOTUSER=$(echo "$ME" | grep -o '"username":"[^"]*"' | head -1 | cut -d'"' -f4)
echo "[ok] Bot encontrado: @$BOTUSER"
echo "Abra https://t.me/$BOTUSER , clique em INICIAR (Start) e mande 'oi'."
CHAT=""
for i in 1 2 3 4 5; do
  read -r -p "Depois de mandar o 'oi', aperte Enter: " _
  UP=$(curl -fsS "https://api.telegram.org/bot$TOKEN/getUpdates" || true)
  CHAT=$(echo "$UP" | grep -o '"chat":{"id":-\{0,1\}[0-9]*' | tail -1 | grep -o -- '-\{0,1\}[0-9]*$' || true)
  [ -n "$CHAT" ] && break
  echo "Ainda nao chegou mensagem. Mande 'oi' para @$BOTUSER."
done
[ -n "$CHAT" ] || parar "Nao recebi a sua mensagem no bot."
echo "[ok] Seu chat_id: $CHAT"

SENHA=$(segredo | cut -c1-16)
cat > .env <<ENV
FREQTRADE__TELEGRAM__ENABLED=true
FREQTRADE__TELEGRAM__TOKEN=$TOKEN
FREQTRADE__TELEGRAM__CHAT_ID=$CHAT
FREQTRADE__API_SERVER__USERNAME=painel
FREQTRADE__API_SERVER__PASSWORD=$SENHA
FREQTRADE__API_SERVER__JWT_SECRET_KEY=$(segredo)
FREQTRADE__API_SERVER__WS_TOKEN=$(segredo)
TELEGRAM_TOKEN=$TOKEN
TELEGRAM_CHAT_ID=$CHAT
ENV
chmod 600 .env
mkdir -p ../user_data/logs ../user_data/memecoin
echo "[ok] .env criado (fica so no seu computador)"

echo "Baixando e ligando (a primeira vez pode levar alguns minutos)..."
docker compose up -d || parar "O Docker nao conseguiu ligar o bot. Me mande a mensagem de erro (sem o token)."
curl -fsS -X POST "https://api.telegram.org/bot$TOKEN/sendMessage" \
  --data-urlencode "chat_id=$CHAT" \
  --data-urlencode "text=Instalacao concluida! Bot Donchian em MODO SIMULADO (1000 USDT ficticios) e scanner de memecoins em PAPEL ligados. Mande /help." >/dev/null || true

echo
echo "=== PRONTO ==="
echo "Telegram: chat com @$BOTUSER  (/status /profit /daily /balance /help)"
echo "Painel: http://127.0.0.1:8080  usuario: painel  senha: $SENHA  (tambem salva no .env)"
echo "Desligar: docker compose down   Ligar: docker compose up -d"
echo "Relatorio memecoin: docker compose run --rm memecoin-scanner python memecoin/relatorio.py"
