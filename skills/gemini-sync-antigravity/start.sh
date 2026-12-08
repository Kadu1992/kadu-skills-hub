#!/usr/bin/env bash
# Sobe o servidor MCP local + tunel Tailscale (Linux/macOS).
# Uso: ./start.sh [porta]
set -euo pipefail
cd "$(dirname "$0")"

passo() { echo "[start] $*"; }
aviso() { echo "[aviso] $*"; }

PY="python3"
command -v "$PY" >/dev/null 2>&1 || { echo "Python 3 nao encontrado."; exit 1; }
"$PY" - <<'EOF'
import sys
if sys.version_info < (3, 10):
    sys.exit("Python 3.10 ou superior e necessario.")
EOF

if [ ! -x ".venv/bin/python" ]; then
  passo "Criando ambiente virtual (.venv)..."
  "$PY" -m venv .venv
fi
passo "Instalando dependencias..."
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt

if [ ! -f ".env" ]; then
  cp .env.example .env
  passo ".env criado a partir do .env.example."
fi

get_valor() {
  [ -f .env ] || return 0
  grep -E "^[[:space:]]*$1[[:space:]]*=" .env | head -n1 | cut -d= -f2- | sed 's/^["'\'']//; s/["'\'']$//'
}

set_valor() {
  local nome="$1" valor="$2"
  if grep -qE "^[[:space:]]*$nome[[:space:]]*=" .env; then
    "$PY" - "$nome" "$valor" <<'EOF'
import sys, pathlib
nome, valor = sys.argv[1], sys.argv[2]
p = pathlib.Path(".env")
linhas = p.read_text(encoding="utf-8").splitlines()
for i, l in enumerate(linhas):
    if l.strip().startswith(nome + "="):
        linhas[i] = f"{nome}={valor}"
p.write_text("\n".join(linhas) + "\n", encoding="utf-8")
EOF
  else
    printf '%s=%s\n' "$nome" "$valor" >> .env
  fi
}

if [ -z "$(get_valor MCP_API_TOKEN)" ]; then
  set_valor MCP_API_TOKEN "$("$PY" -c 'import secrets; print(secrets.token_urlsafe(32))')"
  passo "Token OAuth gerado e salvo no .env."
fi

PORT="${1:-$(get_valor MCP_PORT)}"
PORT="${PORT:-8000}"
set_valor MCP_PORT "$PORT"

BASE_URL="$(get_valor MCP_BASE_URL)"
if [ -z "$BASE_URL" ] && command -v tailscale >/dev/null 2>&1; then
  passo "Abrindo tunel Tailscale na porta $PORT..."
  tailscale funnel --bg "$PORT" >/dev/null || true
  sleep 3
  BASE_URL="$(tailscale funnel status 2>/dev/null | grep -oE 'https://[A-Za-z0-9.-]+\.ts\.net' | head -n1 || true)"
  if [ -n "$BASE_URL" ]; then
    set_valor MCP_BASE_URL "$BASE_URL"
    passo "URL publica salva no .env: $BASE_URL"
  fi
fi
[ -n "$BASE_URL" ] || aviso "MCP_BASE_URL vazio: defina a URL https do tunel para o Gemini alcançar o servidor."

mkdir -p logs
passo "Iniciando servidor MCP..."
nohup .venv/bin/python server.py > logs/server.out.log 2>&1 &
echo $! > .server.pid

for _ in $(seq 1 40); do
  sleep 0.5
  if curl -fsS "http://127.0.0.1:$PORT/.well-known/oauth-authorization-server" >/dev/null 2>&1; then
    pronto=1
    break
  fi
done
[ "${pronto:-0}" = "1" ] || aviso "O servidor nao respondeu em 20s. Veja logs/server.out.log"

echo
echo "=========================================================="
echo " Servidor local : http://127.0.0.1:$PORT"
[ -n "$BASE_URL" ] && echo " URL do Gemini  : $BASE_URL/mcp"
echo " Client ID      : $(get_valor MCP_CLIENT_ID)"
echo " Client secret  : valor de MCP_API_TOKEN no .env"
echo " Logs           : logs/server.out.log"
echo " PID            : $(cat .server.pid)"
echo "=========================================================="
echo
echo "Para parar: kill \$(cat .server.pid)"
