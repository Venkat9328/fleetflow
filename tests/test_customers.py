"""
Tests for /customers endpoint
Covers: Create, Read All, Read Single, Update, Delete
Plus:   Duplicate email, missing required fields
"""
from .test_data import CUSTOMER_1, CUSTOMER_2, create_customer


# ── CREATE ────────────────────────────────────────────────────────────────────

def test_create_customer_success(client):
    res = create_customer(client)
    assert res.status_code == 201
    body = res.get_json()
    assert body["name"] == "Ananya Sharma"
    assert body["email"] == "ananya.sharma@gmail.com"
    assert "id" in body

def test_create_customer_missing_email(client):
    res = client.post("/customers", json={"name": "Test", "delivery_address": "Somewhere"})
    assert res.status_code == 400

def test_create_customer_missing_address(client):
    res = client.post("/customers", json={"name": "Test", "email": "test@test.com"})
    assert res.status_code == 400

def test_create_customer_duplicate_email(client):
    create_customer(client, CUSTOMER_1)
    res = create_customer(client, CUSTOMER_1)
    assert res.status_code == 409

def test_create_customer_empty_body(client):
    res = client.post("/customers", json={})
    assert res.status_code == 400


# ── READ ALL ──────────────────────────────────────────────────────────────────

def test_get_all_customers_empty(client):
    res = client.get("/customers")
    assert res.status_code == 200
    assert res.get_json() == []

def test_get_all_customers(client):
    create_customer(client, CUSTOMER_1)
    create_customer(client, CUSTOMER_2)
    res = client.get("/customers")
    assert len(res.get_json()) == 2


# ── READ SINGLE ───────────────────────────────────────────────────────────────

def test_get_single_customer_success(client):
    created = create_customer(client).get_json()
    res = client.get(f"/customers/{created['id']}")
    assert res.status_code == 200
    assert res.get_json()["email"] == "ananya.sharma@gmail.com"

def test_get_single_customer_not_found(client):
    res = client.get("/customers/9999")
    assert res.status_code == 404


# ── UPDATE ────────────────────────────────────────────────────────────────────

def test_update_customer_address(client):
    created = create_customer(client).get_json()
    new_address = "99, HSR Layout, Bengaluru - 560102"
    res = client.put(f"/customers/{created['id']}", json={"delivery_address": new_address})
    assert res.status_code == 200
    assert res.get_json()["delivery_address"] == new_address

def test_update_customer_not_found(client):
    res = client.put("/customers/9999", json={"name": "Ghost"})
    assert res.status_code == 404


# ── DELETE ────────────────────────────────────────────────────────────────────

def test_delete_customer_success(client):
    created = create_customer(client).get_json()
    res = client.delete(f"/customers/{created['id']}")
    assert res.status_code == 200
    assert client.get(f"/customers/{created['id']}").status_code == 404

def test_delete_customer_not_found(client):
    res = client.delete("/customers/9999")
    assert res.status_code == 404
