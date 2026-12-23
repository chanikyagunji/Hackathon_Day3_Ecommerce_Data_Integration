"""Backend API tests. Run with a test database, like test_pipeline.py."""
import pytest

import m3_load_mysql
from src.common import DB_NAME, RAW
from web.app import app

if "test" not in DB_NAME.lower():
    pytest.skip("set DB_NAME to a *test* database; these tests drop it", allow_module_level=True)


@pytest.fixture(scope="module")
def client():
    m3_load_mysql.create_database(reset=True)
    m3_load_mysql.load(RAW)
    return app.test_client()


def test_summary_and_filters(client):
    assert client.get("/api/health").json == {"status": "ok"}
    assert client.get("/api/summary").json["total_orders"] == 520
    body = client.get("/api/orders?source=MOBILE_APP&status=DELIVERED&per_page=5").json
    assert len(body["data"]) == 5
    assert all(r["source_system"] == "MOBILE_APP" and r["order_status"] == "DELIVERED" for r in body["data"])


def test_detail_and_reports(client):
    order = client.get("/api/orders/WEB:WEB1001").json
    assert order["items"] and "payments" in order
    assert client.get("/api/customers/CUST9001").json["customer_id"] != "CUST9001"
    for name in client.get("/api/reports").json:
        assert client.get(f"/api/reports/{name}").status_code == 200
    assert client.get("/api/reconciliation?type=PAYMENT_WITHOUT_ORDER").json["count"] == 3


def test_bad_input(client):
    assert client.get("/api/orders?per_page=1000").status_code == 400
    assert client.get("/api/orders?date_from=yesterday").status_code == 400
    assert client.get("/api/orders/NOPE").status_code == 404
    assert client.get("/api/reports/nope").status_code == 404


def test_load_needs_key(client, monkeypatch):
    monkeypatch.delenv("API_KEY", raising=False)
    assert client.post("/api/load/batch_01").status_code == 403
    monkeypatch.setenv("API_KEY", "secret")
    assert client.post("/api/load/batch_01", headers={"X-API-Key": "wrong"}).status_code == 401
    headers = {"X-API-Key": "secret"}
    assert client.post("/api/load/nope", headers=headers).status_code == 404
    first = client.post("/api/load/batch_01", headers=headers).json["result"]
    again = client.post("/api/load/batch_01", headers=headers).json["result"]
    assert sum(r["rows_new_or_changed"] for r in first) > 0
    assert sum(r["rows_new_or_changed"] for r in again) == 0
