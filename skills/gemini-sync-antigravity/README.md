# Gemini Local MCP via Tailscale

<p align="center">
  <img src="capa.jpg" alt="Arquitetura Gemini Web Local MCP">
</p>

Conecte o **Gemini Web** a qualquer pasta do seu computador para ler, escrever, buscar arquivos e rodar comandos no terminal — com OAuth 2.0 e um túnel privado do Tailscale.

Este repositório é um **template**: você clona, aponta para o seu projeto e personaliza pelo `.env`. Nenhum caminho, token ou host de terceiros está no código.

## 🧠 Como funciona a arquitetura

O Gemini Web roda na nuvem do Google: não abre pastas locais nem executa comandos na sua máquina. A conexão acontece em 3 camadas:

1. **O servidor MCP (`server.py`):** sobe em `127.0.0.1` e trava todas as operações na pasta definida em `MCP_PROJECT_DIR`.
2. **Tailscale Funnel:** expõe essa porta local em uma URL HTTPS fixa, sem abrir porta no roteador.
3. **OAuth 2.0:** o próprio servidor implementa os endpoints que o Gemini exige e recusa qualquer chamada sem token.

```text
[Gemini Web (nuvem)]
      │  HTTPS + OAuth 2.0 (Streamable HTTP)
      ▼
[Tailscale Funnel] ──► https://sua-maquina.tailXXXX.ts.net/mcp
      │
      ▼
[server.py (FastMCP + Uvicorn, porta 8000)]
      │
      ▼
[pasta do seu projeto]
```

## 🛠️ O que o Gemini pode fazer

| Ferramenta | O que faz |
| :--- | :--- |
| `listar_pasta` | Lista arquivos e subpastas do projeto. |
| `ler_arquivo` | Lê o conteúdo completo de um arquivo. |
| `buscar_arquivos` | Busca arquivos pelo nome (máx. 50). |
| `escrever_arquivo` | Cria ou sobrescreve um arquivo. |
| `editar_arquivo` | Substitui um trecho exato de texto. |
| `buscar_conteudo` | Procura um texto dentro dos arquivos (grep, máx. 50). |
| `executar_comando` | Roda um comando de terminal na pasta (30 s). |

O acesso a `.env`, `.git` e `.venv` é bloqueado, e qualquer caminho fora da pasta do projeto é recusado.

## ✅ Requisitos

- **Python 3.10+** no PATH.
- **Tailscale** instalado e logado, com Funnel habilitado na sua tailnet (o plano gratuito serve).
- Uma conta Google com acesso ao **Gemini Web**.

## 🚀 Instalação

### 1. Clonar

```bash
git clone https://github.com/SEU-USUARIO/gemini-sync-antigravity.git
cd gemini-sync-antigravity
```

### 2. Iniciar

Windows (PowerShell):

```powershell
.\start.ps1
```

Linux/macOS:

```bash
chmod +x start.sh && ./start.sh
```

O script é idempotente: cria o `.venv`, instala as dependências, gera o `.env` com um token aleatório, abre o túnel Tailscale, sobe o servidor e imprime tudo o que você precisa.

### 3. Conectar no Gemini Web

Em **Configurações → Extensões → Adicionar conector personalizado**:

| Campo | Valor |
| :--- | :--- |
| URL do servidor | `https://sua-maquina.tailXXXX.ts.net/mcp` |
| ID do cliente | valor de `MCP_CLIENT_ID` (padrão `gemini-mcp-client`) |
| Chave secreta | valor de `MCP_API_TOKEN` no `.env` |

A conexão fica salva: pode parar e religar o servidor quando quiser, sem reconfigurar.

## 🎛️ Personalize

| Variável | Para que serve | Padrão |
| :--- | :--- | :--- |
| `MCP_PROJECT_DIR` | Pasta que o Gemini pode acessar | pasta atual |
| `MCP_BASE_URL` | URL https do túnel (o start preenche) | vazio |
| `MCP_API_TOKEN` | Segredo OAuth (o start gera) | vazio |
| `MCP_CLIENT_ID` | ID do cliente no conector | `gemini-mcp-client` |
| `MCP_PORT` | Porta local do servidor | `8000` |
| `MCP_ALLOW_EXEC` | Liga/desliga o `executar_comando` | `true` |

Exemplo para liberar só um projeto específico:

```env
MCP_PROJECT_DIR=C:\dev\meu-projeto
MCP_ALLOW_EXEC=false
```

## 🧩 As Skills (o cérebro e o motor)

- ⚙️ **[gemini-sync-antigravity](skills/gemini-sync-antigravity/SKILL.md):** automação local — liga o servidor, abre o túnel e mantém tudo rodando.
- 🧠 **[projetos-locais-mcp](skills/projetos-locais-mcp/SKILL.md):** regra para o Gemini Web — mapear a pasta e ler `AGENTS.md`, `README.md` e `.cursorrules` antes de alterar qualquer arquivo.

## 🔐 Segurança

- O `MCP_API_TOKEN` é uma senha: não versione o `.env`, não cole em print e não compartilhe.
- `executar_comando` dá acesso de terminal à pasta do projeto. Deixe `MCP_ALLOW_EXEC=false` se não precisar.
- Desligue o túnel quando terminar de usar:

```powershell
tailscale funnel --https=443 off
```

- Para parar o servidor: `Stop-Process -Id <PID> -Force` (Windows) ou `kill $(cat .server.pid)` (Linux/macOS).

## 📁 Estrutura

```text
server.py              servidor MCP (FastMCP + OAuth 2.0)
start.ps1 / start.sh   instala, configura e sobe tudo
.env.example           modelo de configuração
requirements.txt       dependências Python
skills/                as duas skills do ecossistema
```

## 📄 Licença

Uso livre para estudo e uso pessoal. Se evoluir, mande um pull request.
