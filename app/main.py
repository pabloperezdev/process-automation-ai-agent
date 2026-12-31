from dataclasses import asdict

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .core import Request, decide, triage

app = FastAPI(title="Process Automation AI Agent", version="0.1.0")
STORE: dict[str, Request] = {}


class CreateRequest(BaseModel):
    text: str = Field(min_length=3, max_length=2000)


class Decision(BaseModel):
    approve: bool
    approver: str
    can_approve: bool = False


@app.get("/", include_in_schema=False)
def demo_ui():
    """Demo visual para recrutadores: fluxo completo no navegador."""
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/requests", status_code=201)
def create(payload: CreateRequest):
    req = triage(payload.text)
    STORE[req.id] = req
    return asdict(req)


@app.get("/requests/{request_id}")
def get(request_id: str):
    req = STORE.get(request_id)
    if not req:
        raise HTTPException(404, "solicitação não encontrada")
    return asdict(req)


@app.post("/requests/{request_id}/decision")
def decision(request_id: str, payload: Decision):
    req = STORE.get(request_id)
    if not req:
        raise HTTPException(404, "solicitação não encontrada")
    try:
        return asdict(decide(req, payload.approve, payload.approver, payload.can_approve))
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
