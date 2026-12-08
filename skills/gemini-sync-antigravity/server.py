"""Servidor MCP local para o Gemini Web.

Conecta o Gemini Web a uma pasta do seu computador via FastMCP + OAuth 2.0,
exposta por Tailscale Funnel. Nenhum dado pessoal: tudo vem do arquivo .env.
"""

import base64
import os
import secrets
import subprocess
from pathlib import Path
from urllib.parse import urlencode, urlparse

import uvicorn
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from starlette.requests import Request
from starlette.responses import JSONResponse, RedirectResponse
from starlette.routing import Route


# ------------------------------------------------------------------ configuração


def _carregar_env() -> None:
    """Lê o .env ao lado deste arquivo, sem sobrescrever variáveis já definidas."""
    env_file = Path(__file__).resolve().parent / ".env"
    if not env_file.is_file():
        return
    for linha in env_file.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        os.environ.setdefault(chave.strip(), valor.strip().strip('"').strip("'"))


_carregar_env()

# Pasta liberada para o Gemini: MCP_PROJECT_DIR ou o diretório atual.
_pasta = os.environ.get("MCP_PROJECT_DIR", "").strip()
BASE_DIR = Path(_pasta).expanduser().resolve() if _pasta else Path.cwd().resolve()

PORT = int(os.environ.get("MCP_PORT", "8000"))
BASE_URL = os.environ.get("MCP_BASE_URL", "").strip().rstrip("/") or f"http://127.0.0.1:{PORT}"
HOST_PUBLICO = urlparse(BASE_URL).hostname or "127.0.0.1"
CLIENT_ID = os.environ.get("MCP_CLIENT_ID", "gemini-mcp-client").strip() or "gemini-mcp-client"
ALLOW_EXEC = os.environ.get("MCP_ALLOW_EXEC", "true").strip().lower() not in ("false", "0", "no")


def _carregar_token() -> str:
    """Token secreto OAuth: precisa existir no .env ou no ambiente."""
    token = os.environ.get("MCP_API_TOKEN", "").strip()
    if token:
        return token
    raise RuntimeError(
        "MCP_API_TOKEN ausente. Defina no .env ou rode start.ps1 / start.sh para gerar um."
    )


CLIENT_SECRET = _carregar_token()

# Códigos de autorização e tokens Bearer válidos nesta execução.
AUTH_CODES: set[str] = set()
ACTIVE_TOKENS: set[str] = {CLIENT_SECRET}

MCP_INSTRUCTIONS = (
    "Antes de sugerir codigo ou alterar arquivos, chame listar_pasta para mapear a "
    "estrutura e use ler_arquivo para absorver AGENTS.md, README.md ou .cursorrules. "
    "Nunca apague arquivos nem rode comandos destrutivos sem confirmacao do usuario."
)

# stateless_http evita erro 404 de sessao antiga no Gemini Web; allowed_hosts libera o tunel.
mcp = FastMCP(
    "Local Project MCP",
    instructions=MCP_INSTRUCTIONS,
    stateless_http=True,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["127.0.0.1:*", "localhost:*", HOST_PUBLICO],
    ),
)

# Rotas OAuth publicas exigidas pelo fluxo do Gemini Web.
PUBLIC_PATHS = {
    "/.well-known/oauth-protected-resource",
    "/.well-known/oauth-protected-resource/mcp",
    "/.well-known/oauth-authorization-server",
    "/authorize",
    "/token",
}


# Middleware ASGI puro: exige Bearer em /mcp e evita bugs de streaming do BaseHTTPMiddleware.
class AuthMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        headers = {k.decode("latin1").lower(): v.decode("latin1") for k, v in scope.get("headers", [])}

        if path in PUBLIC_PATHS:
            await self.app(scope, receive, send)
            return

        auth = headers.get("authorization", "")
        token = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
        if not token or token not in ACTIVE_TOKENS:
            resp = JSONResponse(
                {"error": "nao autorizado"},
                status_code=401,
                headers={
                    "WWW-Authenticate": (
                        f'Bearer resource_metadata="{BASE_URL}/.well-known/oauth-protected-resource"'
                    )
                },
            )
            await resp(scope, receive, send)
            return

        await self.app(scope, receive, send)


# Informa ao Gemini qual recurso esta protegido e qual servidor de autorizacao usar.
async def oauth_protected_resource(request: Request):
    return JSONResponse({
        "resource": f"{BASE_URL}/mcp",
        "authorization_servers": [BASE_URL],
    })


# Metadados OAuth 2.0 suportados por este servidor.
async def oauth_authorization_server(request: Request):
    return JSONResponse({
        "issuer": BASE_URL,
        "authorization_endpoint": f"{BASE_URL}/authorize",
        "token_endpoint": f"{BASE_URL}/token",
        "response_types_supported": ["code"],
        "grant_types_supported": ["authorization_code"],
        "code_challenge_methods_supported": ["S256", "plain"],
        "token_endpoint_auth_methods_supported": ["client_secret_post", "client_secret_basic"],
    })


# Valida o client_id e devolve o code temporario para o redirect_uri do Google.
async def oauth_authorize(request: Request):
    client_id = request.query_params.get("client_id", "")
    redirect_uri = request.query_params.get("redirect_uri", "")
    state = request.query_params.get("state", "")
    if client_id != CLIENT_ID or not redirect_uri:
        return JSONResponse({"error": "invalid_client"}, status_code=400)

    code = secrets.token_urlsafe(24)
    AUTH_CODES.add(code)
    params = {"code": code}
    if state:
        params["state"] = state
    return RedirectResponse(f"{redirect_uri}?{urlencode(params)}")


# Troca code + client_secret (POST ou Basic) por um access_token Bearer.
async def oauth_token(request: Request):
    form = await request.form()
    code = str(form.get("code", ""))
    client_id = str(form.get("client_id", ""))
    client_secret = str(form.get("client_secret", ""))

    auth_header = request.headers.get("Authorization", "")
    if auth_header.lower().startswith("basic ") and (not client_id or not client_secret):
        try:
            decoded = base64.b64decode(auth_header[6:].strip()).decode("utf-8")
            basic_id, basic_secret = decoded.split(":", 1)
            client_id = client_id or basic_id
            client_secret = client_secret or basic_secret
        except Exception:
            pass

    if client_id != CLIENT_ID or client_secret != CLIENT_SECRET or code not in AUTH_CODES:
        return JSONResponse({"error": "invalid_grant"}, status_code=400)

    AUTH_CODES.discard(code)
    access_token = secrets.token_urlsafe(32)
    ACTIVE_TOKENS.add(access_token)
    return JSONResponse(
        {"access_token": access_token, "token_type": "Bearer", "expires_in": 86400},
        headers={"Cache-Control": "no-store", "Pragma": "no-cache"},
    )


# Resolve um caminho garantindo que ele fique dentro de BASE_DIR.
PROTEGIDOS = {".env", ".git", ".venv"}


def _resolver_seguro(caminho_relativo: str) -> Path:
    alvo = (BASE_DIR / caminho_relativo).resolve()
    if alvo != BASE_DIR and BASE_DIR not in alvo.parents:
        raise ValueError("Acesso negado: caminho fora da pasta do projeto.")
    if any(parte in PROTEGIDOS for parte in alvo.relative_to(BASE_DIR).parts):
        raise ValueError("Acesso negado a arquivos de configuracao e segredos.")
    return alvo


# ---------------------------------------------------------------- ferramentas MCP


@mcp.tool()
def listar_pasta(subpasta: str = "") -> list[str]:
    """Lista arquivos e subpastas dentro do projeto."""
    alvo = _resolver_seguro(subpasta)
    if not alvo.is_dir():
        raise ValueError(f"'{subpasta}' nao e uma pasta valida.")
    return [p.name + ("/" if p.is_dir() else "") for p in sorted(alvo.iterdir())]


@mcp.tool()
def ler_arquivo(caminho: str) -> str:
    """Le o conteudo completo de um arquivo do projeto."""
    alvo = _resolver_seguro(caminho)
    if not alvo.is_file():
        raise ValueError(f"Arquivo nao encontrado: '{caminho}'.")
    return alvo.read_text(encoding="utf-8", errors="replace")


@mcp.tool()
def buscar_arquivos(termo: str) -> list[str]:
    """Busca arquivos pelo nome (maximo 50 resultados)."""
    termo_lower = termo.lower()
    resultados = []
    for p in BASE_DIR.rglob("*"):
        if p.is_file() and termo_lower in p.name.lower():
            resultados.append(str(p.relative_to(BASE_DIR)))
            if len(resultados) >= 50:
                break
    return resultados


@mcp.tool()
def escrever_arquivo(caminho: str, conteudo: str) -> str:
    """Cria ou sobrescreve um arquivo dentro do projeto."""
    alvo = _resolver_seguro(caminho)
    alvo.parent.mkdir(parents=True, exist_ok=True)
    alvo.write_text(conteudo, encoding="utf-8")
    return f"Arquivo salvo: '{caminho}'."


@mcp.tool()
def editar_arquivo(caminho: str, texto_antigo: str, texto_novo: str) -> str:
    """Substitui um trecho exato de texto em um arquivo existente."""
    alvo = _resolver_seguro(caminho)
    if not alvo.is_file():
        raise ValueError(f"Arquivo nao encontrado: '{caminho}'.")
    conteudo = alvo.read_text(encoding="utf-8")
    if texto_antigo not in conteudo:
        raise ValueError("O texto_antigo nao foi encontrado no arquivo.")
    alvo.write_text(conteudo.replace(texto_antigo, texto_novo, 1), encoding="utf-8")
    return f"Arquivo editado: '{caminho}'."


@mcp.tool()
def buscar_conteudo(texto: str) -> list[str]:
    """Busca um texto dentro dos arquivos do projeto, estilo grep (maximo 50 linhas)."""
    texto_lower = texto.lower()
    resultados = []
    for p in BASE_DIR.rglob("*"):
        if not p.is_file():
            continue
        try:
            for i, linha in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                if texto_lower in linha.lower():
                    resultados.append(f"{p.relative_to(BASE_DIR)}:{i}: {linha.strip()[:120]}")
                    if len(resultados) >= 50:
                        return resultados
        except OSError:
            continue
    return resultados


@mcp.tool()
def executar_comando(comando: str) -> str:
    """Roda um comando de terminal dentro da pasta do projeto (timeout de 30s)."""
    if not ALLOW_EXEC:
        raise ValueError("executar_comando esta desativado (MCP_ALLOW_EXEC=false).")

    if os.name == "nt":
        args = ["powershell", "-NoProfile", "-Command", comando]
    else:
        args = ["bash", "-lc", comando]

    res = subprocess.run(
        args, cwd=BASE_DIR, capture_output=True, text=True, timeout=30,
    )
    saida = (res.stdout or "") + (f"\n[STDERR]\n{res.stderr}" if res.stderr else "")
    return f"[Codigo de saida: {res.returncode}]\n{saida.strip()}"


# ---------------------------------------------------------------------- entrada


if __name__ == "__main__":
    app = mcp.streamable_http_app()
    app.routes.extend([
        Route("/.well-known/oauth-protected-resource", oauth_protected_resource),
        Route("/.well-known/oauth-protected-resource/mcp", oauth_protected_resource),
        Route("/.well-known/oauth-authorization-server", oauth_authorization_server),
        Route("/authorize", oauth_authorize),
        Route("/token", oauth_token, methods=["POST"]),
    ])
    app.add_middleware(AuthMiddleware)
    print(f"[mcp] pasta liberada: {BASE_DIR}", flush=True)
    print(f"[mcp] URL publica: {BASE_URL}/mcp", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=PORT)
