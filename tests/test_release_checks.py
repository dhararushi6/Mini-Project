from datetime import date
import hashlib
from uuid import uuid4
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.services.deadlines import notice_reference
from frontend.services.evidence_review import compare_case, source_lines


def test_ledger_isolation(tmp_path, monkeypatch):
    monkeypatch.setenv("FACT_LEDGER_DB_PATH", str(tmp_path / "test.sqlite3"))
    monkeypatch.setenv("LEDGER_TOKEN_HASHES", ",".join(hashlib.sha256(t).hexdigest() for t in (b"a", b"b")))
    client = TestClient(app)
    path = "/api/documents/"
    assert client.get(path + "ledger").status_code in (401, 403)
    assert client.get(path + "ledger", headers={"Authorization": "Bearer other"}).status_code == 403
    doc = str(uuid4())
    for token in ("a", "b"):
        headers = {"Authorization": "Bearer " + token}
        assert client.get(path + "ledger", headers=headers).json()["documents"] == []
        assert client.post(path + "confirm", headers=headers, json={"document_id": doc,
            "filename": token, "facts": [{"field": "name", "value": token}]}).status_code == 200
    assert client.get(path + "ledger", headers={"Authorization": "Bearer a"}).json()["documents"][0]["facts"][0]["value"] == "a"


def test_limited_notice_checks():
    today = date(2026, 12, 7)
    assert notice_reference("Tenant / rental", date(2023, 12, 31), True, today) == date(2024, 2, 29)
    assert notice_reference("Homebuyer / builder", date(2024, 2, 29), True, today) == date(2029, 2, 28)
    assert notice_reference("Tenant / rental", today, False, today) is None
    assert notice_reference("Unknown", today, True, today) is None


def test_comparison_and_source_trace():
    facts = [{"filename": "receipt", "field": "Total paid", "value": "Rs. 2,000"}]
    assert not compare_case({"amount": "2000.00"}, facts)
    assert compare_case({"amount": "3000"}, facts)
    assert source_lines("Asha", [{"page_number": 3, "text": "Order\nCustomer: Asha"}]) == ["Page 3, line 2: Customer: Asha"]
