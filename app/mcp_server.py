"""Servidor MCP mínimo (JSON-RPC 2.0 sobre stdio) com ferramentas seguras.

Ferramentas somente leitura/registro: consultar política e triar solicitação.
Nenhuma ferramenta executa ação sensível sem aprovação humana na API.
"""
import json
import sys
from dataclasses import asdict

from .core import retrieve, triage

TOOLS = [
    {"name": "search_policy", "description": "Busca políticas fictícias com citações",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "triage_request", "description": "Classifica solicitação e indica se exige aprovação",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
]


def handle(message: dict) -> dict:
    method, mid = message.get("method"), message.get("id")
    if method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = message.get("params", {})
        args = params.get("arguments", {})
        if params.get("name") == "search_policy":
            result = {"content": retrieve(args.get("query", ""))}
        elif params.get("name") == "triage_request":
            result = {"content": asdict(triage(args.get("text", "")))}
        else:
            return {"jsonrpc": "2.0", "id": mid,
                    "error": {"code": -32602, "message": "ferramenta desconhecida"}}
    else:
        return {"jsonrpc": "2.0", "id": mid,
                "error": {"code": -32601, "message": "método desconhecido"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def main() -> None:
    for line in sys.stdin:
        if line.strip():
            print(json.dumps(handle(json.loads(line)), ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
