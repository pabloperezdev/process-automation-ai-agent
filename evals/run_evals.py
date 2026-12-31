"""Evals determinísticos de classificação e citação (sem LLM)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core import triage  # noqa: E402

CASES = [
    ("reembolso de hotel", "financeiro", True),
    ("liberar acesso ao painel", "acesso", True),
    ("agendar manutenção do servidor", "operacao", False),
    ("status do chamado", "consulta", False),
]


def main() -> int:
    passed = 0
    for text, category, approval in CASES:
        req = triage(text)
        ok = req.category == category and req.requires_approval == approval and bool(req.citations)
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'} {text!r} -> {req.category}")
    print(f"{passed}/{len(CASES)} evals")
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
