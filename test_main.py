import os
from unittest.mock import patch

os.environ["DATABASE_URL"] = "postgresql://fake/fake"

with patch("psycopg2.connect"):
    import main

from fastapi.testclient import TestClient

client = TestClient(main.app)


def test_post_invalid_amount_returns_422():
    r = client.post("/expenses", json={"name": "Test", "amount": "abc"})
    assert r.status_code == 422


def test_post_missing_field_returns_422():
    r = client.post("/expenses", json={"name": "Test"})
    assert r.status_code == 422


def test_get_non_integer_id_returns_422():
    r = client.get("/expenses/abc")
    assert r.status_code == 422