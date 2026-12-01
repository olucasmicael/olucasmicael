# Instalador do bot em MODO SIMULADO (sem dinheiro real, sem chave de corretora).
# Rode com dois cliques em INSTALAR-WINDOWS.bat
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Segredo { $b = New-Object byte[] 32; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b); ($b | ForEach-Object { $_.ToString("x2") }) -join "" }
function Parar($msg) { Write-Host ""; Write-Host "PAROU: $msg" -ForegroundColor Red; exit 1 }

Write-Host "=== Instalador do bot (modo SIMULADO, sem dinheiro real) ===" -ForegroundColor Cyan

# 1) Docker
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Start-Process "https://www.docker.com/products/docker-desktop/"
    Parar "Docker Desktop nao esta instalado. Abri a pagina de download: instale, reinicie o PC, abra o Docker Desktop e rode este instalador de novo."
}
docker info *> $null
if ($LASTEXITCODE -ne 0) { Parar "O Docker Desktop esta instalado mas nao esta ligado. Abra o Docker Desktop, espere aparecer 'Engine running' e rode de novo." }
Write-Host "[ok] Docker funcionando" -ForegroundColor Green

# 2) Telegram
Write-Host ""
Write-Host "No Telegram: abra o @BotFather (selo azul), mande /newbot, escolha nome e usuario terminado em 'bot'."
Write-Host "Ele vai te dar um TOKEN (ex.: 123456789:AAH...). Ele e uma senha: nao mande para ninguem."
$token = (Read-Host "Cole aqui o TOKEN e aperte Enter").Trim()
if ($token -notmatch '^\d+:[A-Za-z0-9_-]{30,}$') { Parar "Esse token nao parece valido. Copie de novo a mensagem do BotFather." }
try { $me = Invoke-RestMethod "https://api.telegram.org/bot$token/getMe" } catch { Parar "O Telegram recusou o token. Confira se copiou inteiro." }
$botuser = $me.result.username
Write-Host "[ok] Bot encontrado: @$botuser" -ForegroundColor Green
Start-Process "https://t.me/$botuser"
Write-Host ""
Write-Host "Abri o seu bot no Telegram. Clique em INICIAR (Start) e mande 'oi' para ele."
$chat = $null
for ($i = 1; $i -le 5 -and -not $chat; $i++) {
    Read-Host "Depois de mandar o 'oi', aperte Enter aqui" | Out-Null
    $up = Invoke-RestMethod "https://api.telegram.org/bot$token/getUpdates"
    $msgs = @($up.result | Where-Object { $_.message -and $_.message.chat.type -eq "private" })
    if ($msgs.Count -gt 0) { $chat = $msgs[-1].message.chat.id } else { Write-Host "Ainda nao chegou mensagem. Mande 'oi' para @$botuser e tente de novo." -ForegroundColor Yellow }
}
if (-not $chat) { Parar "Nao recebi a sua mensagem no bot." }
Write-Host "[ok] Seu chat_id: $chat" -ForegroundColor Green

# 3) Senhas do painel (geradas automaticamente)
$senha = (Segredo).Substring(0, 16)
$linhas = @(
  "FREQTRADE__TELEGRAM__ENABLED=true",
  "FREQTRADE__TELEGRAM__TOKEN=$token",
  "FREQTRADE__TELEGRAM__CHAT_ID=$chat",
  "FREQTRADE__API_SERVER__USERNAME=painel",
  "FREQTRADE__API_SERVER__PASSWORD=$senha",
  "FREQTRADE__API_SERVER__JWT_SECRET_KEY=$(Segredo)",
  "FREQTRADE__API_SERVER__WS_TOKEN=$(Segredo)",
  "TELEGRAM_TOKEN=$token",
  "TELEGRAM_CHAT_ID=$chat"
)
[IO.File]::WriteAllLines("$PSScriptRoot\.env", $linhas)
New-Item -ItemType Directory -Force -Path "..\user_data\logs", "..\user_data\memecoin" | Out-Null
Write-Host "[ok] Arquivo .env criado (fica so no seu PC)" -ForegroundColor Green

# 4) Ligar
Write-Host ""
Write-Host "Baixando e ligando (a primeira vez pode levar alguns minutos)..."
docker compose up -d
if ($LASTEXITCODE -ne 0) { Parar "O Docker nao conseguiu ligar o bot. Tire um print desta tela e me mande (sem o token)." }

$texto = "Instalacao concluida! Bot Donchian em MODO SIMULADO (1000 USDT ficticios) e scanner de memecoins em PAPEL ligados. Mande /help para ver os comandos."
Invoke-RestMethod -Method Post "https://api.telegram.org/bot$token/sendMessage" -Body @{ chat_id = $chat; text = $texto } | Out-Null

Write-Host ""
Write-Host "=== PRONTO ===" -ForegroundColor Cyan
Write-Host "Telegram: abra o chat com @$botuser. Comandos: /status /profit /daily /balance /help"
Write-Host "Painel no navegador: http://127.0.0.1:8080  usuario: painel  senha: $senha"
Write-Host "(a senha tambem fica salva no arquivo .env desta pasta)"
Write-Host "Para desligar: PARAR.bat   Para ligar de novo: LIGAR.bat   Relatorio memecoin: RELATORIO-MEMECOIN.bat"
Write-Host "Deixe o PC ligado e sem suspender: o bot decide 1 vez por dia (21h de Brasilia)."
