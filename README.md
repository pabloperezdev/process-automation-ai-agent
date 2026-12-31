# Process Automation AI Agent

Agente de triagem e execução de solicitações operacionais com **aprovação humana**, **RAG com citações**, **servidor MCP próprio**, **auditoria** e **evals** — 100% dados fictícios, roda offline, sem chave de LLM.

**▶ Demo online:** https://pabloperezdev.github.io/process-automation-ai-agent/
(versão estática no GitHub Pages, mesmo fluxo fictício, sem backend)

![Preview da demo](docs/demo-preview.svg)

![Arquitetura do fluxo](docs/architecture.svg)

## Problema
Solicitações operacionais (reembolso, acesso, manutenção, status) chegam em texto livre. Automatizar sem controle é risco: ação sensível precisa de humano, decisão precisa de fonte e tudo precisa de trilha.

## Como funciona
1. `POST /requests` classifica a solicitação e busca a política aplicável (RAG com citações `POL-xxx`).
2. Ação sensível fica `awaiting_approval`; somente quem tem `can_approve` decide (estagiário vê, supervisor aprova).
3. Toda transição entra na trilha de auditoria com ator e horário.
4. Ferramentas MCP (`search_policy`, `triage_request`) expõem consulta/triagem sem executar ação sensível.

## Rodar
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# Abra a demo visual: http://localhost:8000
```
Ou `docker compose up --build` e abra http://localhost:8000.

Na demo: envie a solicitação, veja as citações do RAG, aprove/rejeite como humano
(desmarque `can_approve` para ver o bloqueio) e confira a trilha de auditoria.

## Testes e evals
```bash
pytest -q
python evals/run_evals.py
```

## Decisões
- Classificador determinístico e RAG lexical nesta fatia: demo reproduzível e testável sem custo; `classify/retrieve` são os pontos de troca por LLM com structured output e pgvector.
- Aprovação é permissão (`can_approve`), não cargo implícito.
- MCP só lê/registra; execução sensível passa pela API com aprovação.

## Roadmap
PostgreSQL+pgvector, LangGraph com estado e retomada, UI React, observabilidade de custo/latência.

## Segurança/LGPD
Dados fictícios, nenhum segredo no repo, conteúdo mínimo nas citações, auditoria append-only por solicitação.
