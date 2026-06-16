"""
Tests for /vehicles endpoint
Covers: Create, Read All, Read Single, Update, Delete
Plus:   Duplicate plate, missing fields, invalid status
"""
from .test_data import VEHICLE_1, VEHICLE_2, create_vehicle


# ── CREATE ────────────────────────────────────────────────────────────────────

def test_create_vehicle_success(client):
    res = create_vehicle(client)
    assert res.status_code == 201
    body = res.get_json()
    assert body["make_model"] == "Toyota HiAce"
    assert body["plate_number"] == "KA-01-AB-1234"
    assert body["status"] == "Available"
    assert "id" in body

def test_create_vehicle_missing_field(client):
    # plate_number is missing
    res = client.post("/vehicles", json={"make_model": "Ford Transit", "capacity_kg": 500})
    assert res.status_code == 400
    assert "Missing required field" in res.get_json()["error"]

def test_create_vehicle_duplicate_plate(client):
    create_vehicle(client)
    res = create_vehicle(client)  # same plate number again
    assert res.status_code == 409

def test_create_vehicle_invalid_status(client):
    payload = {**VEHICLE_1, "status": "Broken"}
    res = client.post("/vehicles", json=payload)
    assert res.status_code == 400


# ── READ ALL ──────────────────────────────────────────────────────────────────

def test_get_all_vehicles_empty(client):
    res = client.get("/vehicles")
    assert res.status_code == 200
    assert res.get_json() == []

def test_get_all_vehicles_returns_multiple(client):
    create_vehicle(client, VEHICLE_1)
    create_vehicle(client, VEHICLE_2)
    res = client.get("/vehicles")
    assert res.status_code == 200
    assert len(res.get_json()) == 2


# ── READ SINGLE ───────────────────────────────────────────────────────────────

def test_get_single_vehicle_success(client):
    created = create_vehicle(client).get_json()
    res = client.get(f"/vehicles/{created['id']}")
    assert res.status_code == 200
    assert res.get_json()["plate_number"] == created["plate_number"]

def test_get_single_vehicle_not_found(client):
    res = client.get("/vehicles/9999")
    assert res.status_code == 404
    assert "not found" in res.get_json()["error"].lower()


# ── UPDATE ────────────────────────────────────────────────────────────────────

def test_update_vehicle_status(client):
    created = create_vehicle(client).get_json()
    res = client.put(f"/vehicles/{created['id']}", json={"status": "InService"})
    assert res.status_code == 200
    assert res.get_json()["status"] == "InService"

def test_update_vehicle_not_found(client):
    res = client.put("/vehicles/9999", json={"status": "Available"})
    assert res.status_code == 404

def test_update_vehicle_invalid_status(client):
    created = create_vehicle(client).get_json()
    res = client.put(f"/vehicles/{created['id']}", json={"status": "OnFire"})
    assert res.status_code == 400


# ── DELETE ────────────────────────────────────────────────────────────────────

def test_delete_vehicle_success(client):
    created = create_vehicle(client).get_json()
    res = client.delete(f"/vehicles/{created['id']}")
    assert res.status_code == 200
    # Confirm it's actually gone
    check = client.get(f"/vehicles/{created['id']}")
    assert check.status_code == 404

def test_delete_vehicle_not_found(client):
    res = client.delete("/vehicles/9999")
    assert res.status_code == 404
