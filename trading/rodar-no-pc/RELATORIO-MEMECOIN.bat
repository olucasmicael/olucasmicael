@echo off
cd /d "%~dp0"
docker compose run --rm memecoin-scanner python memecoin/relatorio.py
pause
