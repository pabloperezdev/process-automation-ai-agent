"""Núcleo determinístico: triagem, RAG simples com citações, aprovação e auditoria.

Sem chave de LLM: o classificador é baseado em regras transparentes para a demo
rodar offline e ser testável. A interface `classify` é o ponto de troca por um
modelo (structured output) sem mudar o workflow.
"""
from __future__ import annotations

import re
import unicodedata
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

POLICIES = [
    {"id": "POL-001", "title": "Reembolso de despesas",
     "text": "Reembolsos acima de R$ 500 exigem aprovação do gestor e nota fiscal anexada."},
    {"id": "POL-002", "title": "Acesso a sistemas",
     "text": "Concessão de acesso privilegiado exige aprovação humana e justificativa registrada."},
    {"id": "POL-003", "title": "Agendamento de manutenção",
     "text": "Manutenção programada pode ser agendada automaticamente em janela fora do horário comercial."},
    {"id": "POL-004", "title": "Consulta de status",
     "text": "Consultas de status são somente leitura e não exigem aprovação."},
]

RULES = [
    ("reembolso", "financeiro", True, "POL-001"),
    ("acesso", "acesso", True, "POL-002"),
    ("manutencao", "operacao", False, "POL-003"),
    ("status", "consulta", False, "POL-004"),
]


def _norm(text: str) -> str:
    return unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()


def retrieve(query: str, top_k: int = 2) -> list[dict]:
    """RAG lexical (TF simples) com citações — substituível por pgvector."""
    terms = set(re.findall(r"[a-z0-9]+", _norm(query)))
    scored = []
    for doc in POLICIES:
        words = set(re.findall(r"[a-z0-9]+", _norm(doc["title"] + " " + doc["text"])))
        score = len(terms & words)
        if score:
            scored.append({**doc, "score": score})
    return sorted(scored, key=lambda d: -d["score"])[:top_k]


@dataclass
class Request:
    text: str
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    category: str = "geral"
    requires_approval: bool = False
    status: str = "received"
    citations: list = field(default_factory=list)
    audit: list = field(default_factory=list)

    def log(self, event: str, actor: str = "agent") -> None:
        self.audit.append({"at": datetime.now(timezone.utc).isoformat(),
                           "event": event, "actor": actor})


def triage(text: str) -> Request:
    req = Request(text=text)
    req.log("received")
    normalized = _norm(text)
    for keyword, category, approval, _policy in RULES:
        if keyword in normalized:
            req.category, req.requires_approval = category, approval
            break
    req.citations = retrieve(text)
    req.log(f"classified:{req.category}")
    req.status = "awaiting_approval" if req.requires_approval else "approved_auto"
    req.log(req.status)
    return req


def decide(req: Request, approve: bool, approver: str, can_approve: bool) -> Request:
    if req.status != "awaiting_approval":
        raise ValueError("solicitação não aguarda aprovação")
    if not can_approve:
        raise PermissionError("usuário sem permissão de aprovação")
    req.status = "executed" if approve else "rejected"
    req.log(req.status, actor=approver)
    return req
