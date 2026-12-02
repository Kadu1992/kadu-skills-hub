# 🧠 Kadu Skills Hub

> **Hub central de Agent Skills abertas, projetado para qualquer agente de IA, editor ou LLM compatível com a especificação de skills (`SKILL.md`).**

Bem-vindo ao catálogo central de skills de inteligência artificial mantido por [Kadu Amstetter](https://github.com/Kadu1992). Aqui você encontra ferramentas, metodologias e fluxos práticos prontos para turbinar agentes autônomos.

---

## 📦 Catálogo de Skills Disponíveis

| Skill | Descrição | Status | Instalação Rápida |
| :--- | :--- | :---: | :--- |
| **[rchify-presenter](./skills/archify-presenter)** | Diagramas executivos interativos em HTML/SVG com ponteiro laser, modo foco de fala e 6 presets corporativos. | 🟢 Ativo | `npx skills add Kadu1992/archify-presenter` |
| **[questions-and-learning](./skills/questions-and-learning)** | Conversão de dúvidas brutas (`questions.md`) em Markdown estruturado por temas e respostas com plano de ação. | 🟢 Ativo | `npx skills add Kadu1992/questions-and-learning` |
| **[chat-context](./skills/chat-context)** | Persistência global de contexto entre sessões com `current_context.md` e histórico imutável ISO 8601. | 🟢 Ativo | `npx skills add Kadu1992/chat-context` |
| **[i-tutor-video](./skills/ai-tutor-video)** | Tutor de estudos com IA sincronizado com vídeo-aulas do YouTube, transcrições e prática real orientada a evidências. | 🟢 Ativo | `npx skills add Kadu1992/ai-tutor-video` |
| **[universal-llm-proxy](./skills/universal-llm-proxy)** | Proxy local OAuth e hub universal de LLMs (Gemini, Claude, ChatGPT/Codex...) com pool de contas sem limite em qualquer IDE no Windows. | 🟢 Ativo | `npx skills add Kadu1992/universal-llm-proxy` |
| **[k-sdd](./skills/k-sdd)** | Framework autônomo de Spec-Driven Development: PRD/FRD (4 pilares), UI Stitch nativo, feedback loop de UAT com rastreabilidade e validação determinística. | 🟢 Ativo | `npx skills add Kadu1992/k-sdd` |
| **[gemini-sync-antigravity](./skills/gemini-sync-antigravity)** | Conecta qualquer projeto local ao Gemini Web via FastMCP + OAuth 2.0 + Tailscale Funnel. (Motor) | 🟢 Ativo | `npx skills add Kadu1992/kadu-skills-hub --skill gemini-sync-antigravity` |
| **[projetos-locais-mcp](./skills/projetos-locais-mcp)** | Skill para o Gemini Web que garante a leitura do contexto (AGENTS.md) antes de modificar arquivos. (Cérebro) | 🟢 Ativo | `npx skills add Kadu1992/kadu-skills-hub --skill projetos-locais-mcp` |

---

## 🚀 Como Instalar e Usar

Você pode instalar qualquer skill deste repositório diretamente pelo terminal usando o gerenciador universal de skills em qualquer ambiente (Codex, Claude Code, Cursor, OpenCode ou Antigravity IDE):

### 1. Instalar o Catálogo Completo:
```bash
npx skills add Kadu1992/kadu-skills-hub
```

### 2. Instalar uma Skill Específica a partir do Hub:
```bash
npx skills add Kadu1992/kadu-skills-hub --skill archify-presenter
npx skills add Kadu1992/kadu-skills-hub --skill questions-and-learning
npx skills add Kadu1992/kadu-skills-hub --skill chat-context
npx skills add Kadu1992/kadu-skills-hub --skill ai-tutor-video
npx skills add Kadu1992/kadu-skills-hub --skill universal-llm-proxy
npx skills add Kadu1992/kadu-skills-hub --skill k-sdd
npx skills add Kadu1992/kadu-skills-hub --skill gemini-sync-antigravity
npx skills add Kadu1992/kadu-skills-hub --skill projetos-locais-mcp
```

### 3. Ou Instalar Diretamente pelo Repositório da Skill:
```bash
npx skills add Kadu1992/archify-presenter
npx skills add Kadu1992/questions-and-learning
npx skills add Kadu1992/chat-context
npx skills add Kadu1992/ai-tutor-video
npx skills add Kadu1992/universal-llm-proxy
npx skills add Kadu1992/k-sdd
npx skills add Kadu1992/gemini-sync-antigravity
```

