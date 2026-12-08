---
name: projetos-locais-mcp
description: Atua sempre que o usuário acionar o servidor MCP local no Gemini Web. Garante a leitura do contexto do projeto antes de qualquer modificação.
category: MCP
---

# Projetos Locais MCP (Gemini Web)

Sempre que o servidor MCP local for acionado por meio do conector personalizado, siga estas regras rigorosamente:

1. Antes de responder, sugerir códigos ou editar arquivos, chame a ferramenta `listar_pasta` para entender a estrutura local.
2. Procure ativamente por arquivos de regras (como `AGENTS.md`, `README.md`, `instructions.md` ou `.cursorrules`). Se existirem, use `ler_arquivo` para absorver as regras do projeto e obedeça-as rigorosamente.
3. Antes de criar ou alterar arquiteturas, verifique se existem pastas de contexto como `.specs/` ou `wiki/` e consulte-as.
4. Nunca apague arquivos ou execute comandos destrutivos no terminal sem confirmação prévia.
