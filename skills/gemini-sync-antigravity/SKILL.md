---
name: gemini-sync-antigravity
description: Skill de infraestrutura e automacao local. Quando acionada no projeto, prepara o .env (gerando token se necessario), sobe o servidor MCP e abre o tunel Tailscale Funnel de forma idempotente.
category: Ferramentas
---

# Gemini Sync Antigravity (Motor e Automacao Local)

Esta e a skill principal do projeto (o **Motor**). Ao ser acionada, ela deve orquestrar a subida do ambiente local sem duplicar processos ou portas.

## O que fazer ao rodar esta skill
1. **Verificar/Gerar `.env`:** Confira se existe `.env` na pasta. Se nao existir, crie a partir do `.env.example` e gere automaticamente um `MCP_API_TOKEN` forte caso esteja vazio, mantendo `MCP_CLIENT_ID=gemini-mcp-client` e apontando `MCP_PROJECT_PATH` para a pasta do projeto se necessario.
2. **Idempotencia de Processos e Tunel:** Verifique se o servidor MCP ja esta escutando na porta `8000` e se o `tailscale funnel` ja esta ativo para a porta `8000`.
   - Se ja estiverem ativos, mantenha-os sem duplicar.
   - Se nao estiverem ativos, inicie o tunel (`tailscale funnel 8000`) e suba o servidor (`python server.py` ou via `start.ps1` / `start.sh`).
   - Se o usuario pedir para parar/fechar/excluir, encerre o servidor e o tunel com seguranca.
3. **Respeitar Contexto Local:** Verifique `AGENTS.md`, `README.md`, `.cursorrules` ou `.specs/` antes de alterar arquivos no projeto.
4. **Seguranca:** Nunca exponha tokens em logs/arquivos versionados e peca confirmacao antes de comandos destrutivos.

*Contraparte no Gemini Web: `projetos-locais-mcp`.*
