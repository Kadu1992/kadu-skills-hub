---
name: gemini-sync-antigravity
description: Skill de infraestrutura e automação local. Sobe o servidor FastMCP, abre o túnel Tailscale e orquestra a comunicação segura com o Gemini Web.
category: Ferramentas
---

# Gemini Sync Antigravity (Servidor Local)

Esta é a skill do Motor/Infraestrutura que roda na máquina do usuário.

## Responsabilidades
1. **Idempotência:** Verifica se o Tailscale já está rodando antes de abrir um novo processo.
2. **Inicialização:** Instala as dependências caso estejam ausentes.
3. **Segurança:** Valida a presença do arquivo `.env` para garantir a injeção do token OAuth 2.0.
4. **Execução:** Mantém o servidor `server.py` ativo, travando as permissões apenas na pasta onde o comando foi iniciado.

*Nota: A contraparte desta skill no Gemini Web é a `projetos-locais-mcp`.*
