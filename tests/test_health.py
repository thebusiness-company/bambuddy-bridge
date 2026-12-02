import sqlite3

import httpx
import pytest
from fastapi.testclient import TestClient

from app import config
from app.clients.bambuddy import BambuddyClient
from app.clients.inventree import InvenTreeClient
from app.db import TABLES


def _mock_clients(monkeypatch, inv_handler, bam_handler):
    def make(handler):
        def _client(self):
            return httpx.AsyncClient(
                base_url=self.base_url,
                headers=self.headers,
                timeout=self.timeout,
                transport=httpx.MockTransport(handler),
            )

        return _client

    monkeypatch.setattr(InvenTreeClient, "_client", make(inv_handler))
    monkeypatch.setattr(BambuddyClient, "_client", make(bam_handler))


@pytest.fixture
def app_client(tmp_path, monkeypatch):
    db_path = str(tmp_path / "bridge.db")
    monkeypatch.setenv("DB_PATH", db_path)
    monkeypatch.setenv("INVENTREE_API_TOKEN", "tok")
    monkeypatch.setenv("BAMBUDDY_API_KEY", "key")
    config.get_settings.cache_clear()
    from app.main import app

    with TestClient(app) as c:
        yield c, db_path
    config.get_settings.cache_clear()


def ok_inventree(request):
    assert request.headers["authorization"] == "Token tok"
    assert request.url.path == "/api/"
    return httpx.Response(200, json={"version": "0.17.1"})


def ok_bambuddy(request):
    assert request.headers["x-api-key"] == "key"
    assert request.url.path == "/api/v1/printers/"
    return httpx.Response(200, json=[{"id": 1}, {"id": 2}])


def test_health_all_ok(app_client, monkeypatch):
    client, _ = app_client
    _mock_clients(monkeypatch, ok_inventree, ok_bambuddy)
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {
        "bridge": "ok",
        "db": "ok",
        "inventree": {"status": "ok", "version": "0.17.1"},
        "bambuddy": {"status": "ok", "printer_count": 2},
    }


def test_health_upstreams_down(app_client, monkeypatch):
    client, _ = app_client

    def boom(request):
        raise httpx.ConnectError("refused")

    _mock_clients(monkeypatch, boom, lambda r: httpx.Response(401))
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["bridge"] == "ok" and body["db"] == "ok"
    assert body["inventree"]["status"].startswith("unreachable")
    assert body["bambuddy"]["status"] == "error: HTTP 401"


def test_db_tables_created(app_client):
    _, db_path = app_client
    con = sqlite3.connect(db_path)
    names = {
        row[0]
        for row in con.execute("SELECT name FROM sqlite_master WHERE type='table'")
    }
    con.close()
    assert set(TABLES) <= names


@pytest.mark.parametrize("path", ["/", "/pos", "/expenses", "/tally"])
def test_placeholder_routes(app_client, path):
    client, _ = app_client
    assert client.get(path).status_code == 200
