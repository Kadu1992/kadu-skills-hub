# Prompt Universal para IA: Configurar `gemini-sync-antigravity`

Copie e cole o bloco abaixo no chat de **qualquer IA** (no seu editor/IDE local ou agente com acesso ao terminal) para que ela configure o projeto, gere o `.env` e o token, suba o servidor MCP e o túnel Tailscale, e pergunte se você quer instalar a skill em escopo **local** ou **global**.

---

```markdown
Quero que você configure e ative o projeto `gemini-sync-antigravity` na minha máquina. Siga estes passos com atenção:

1. **Contexto e Estrutura:**
   - Verifique a pasta atual e leia `README.md`, `.env.example`, `server.py`, `start.ps1` (se existir) e quaisquer regras em `AGENTS.md` ou `.cursorrules`.

2. **Configuração do `.env` e Token:**
   - Se o arquivo `.env` não existir, crie-o a partir de `.env.example`.
   - Se `MCP_API_TOKEN` estiver vazio ou padrão, gere um token seguro automaticamente e salve no `.env`.
   - Garanta `MCP_CLIENT_ID=gemini-mcp-client` e configure `MCP_PROJECT_DIR` para a pasta do projeto alvo (se aplicável).

3. **Subir Servidor MCP e Túnel Tailscale (Idempotente):**
   - Verifique se já existe um servidor rodando na porta `8000` e se o `tailscale funnel` já está ativo para a porta `8000`.
   - Não duplique processos já ativos; inicie apenas o que estiver faltando.
   - Mostre no final a URL do Tailscale Funnel (ex: `https://.../mcp`), o `MCP_CLIENT_ID` e o `MCP_API_TOKEN` gerado para eu conectar no Gemini Web.

4. **Instalação da Skill (Local vs. Global — Pergunte antes de aplicar):**
   - Pergunte-me explicitamente se eu quero instalar a skill `gemini-sync-antigravity` em escopo **LOCAL** (apenas neste projeto/workspace) ou **GLOBAL** (disponível em toda a minha máquina / agente).
   - Após a minha escolha, instale/salve a skill `gemini-sync-antigravity` no escopo escolhido (e, se eu quiser usar no Gemini Web, lembre-me de usar também a skill `projetos-locais-mcp`).
```
