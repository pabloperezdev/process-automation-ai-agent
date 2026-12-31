from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_demo_visual_e_fluxo_completo():
    page = client.get("/")
    assert page.status_code == 200
    assert "Aprovação humana" in page.text
    assert "can_approve" in page.text

    created = client.post("/requests", json={"text": "Preciso de reembolso de despesa"})
    assert created.status_code == 201
    req = created.json()
    assert req["status"] == "awaiting_approval"
    assert req["citations"]

    blocked = client.post(
        f"/requests/{req['id']}/decision",
        json={"approve": True, "approver": "estagiario", "can_approve": False},
    )
    assert blocked.status_code == 403

    done = client.post(
        f"/requests/{req['id']}/decision",
        json={"approve": True, "approver": "supervisor", "can_approve": True},
    )
    assert done.status_code == 200
    assert done.json()["status"] == "executed"
    assert done.json()["audit"][-1]["actor"] == "supervisor"
