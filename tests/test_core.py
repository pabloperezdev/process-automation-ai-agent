import pytest

from app.core import decide, retrieve, triage
from app.mcp_server import handle


def test_reembolso_exige_aprovacao_e_cita_politica():
    req = triage("Preciso de reembolso de despesa de viagem")
    assert req.category == "financeiro"
    assert req.status == "awaiting_approval"
    assert any(c["id"] == "POL-001" for c in req.citations)


def test_consulta_status_automatica():
    req = triage("Qual o status da minha solicitação?")
    assert req.status == "approved_auto"


def test_estagiario_nao_aprova_supervisor_aprova():
    req = triage("Solicito acesso privilegiado ao sistema")
    with pytest.raises(PermissionError):
        decide(req, True, "estagiario", can_approve=False)
    decide(req, True, "supervisor", can_approve=True)
    assert req.status == "executed"
    assert req.audit[-1]["actor"] == "supervisor"


def test_retrieve_sem_match():
    assert retrieve("xyzzy plugh") == []


def test_mcp_tools():
    assert handle({"id": 1, "method": "tools/list"})["result"]["tools"]
    out = handle({"id": 2, "method": "tools/call",
                  "params": {"name": "search_policy", "arguments": {"query": "reembolso"}}})
    assert out["result"]["content"][0]["id"] == "POL-001"
