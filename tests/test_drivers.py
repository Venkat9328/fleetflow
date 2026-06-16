"""
Tests for /drivers endpoint
Covers: Create, Read All, Read Single, Update, Delete
Plus:   Assigning a vehicle, invalid vehicle_id, duplicate license
"""
from .test_data import DRIVER_1, DRIVER_2, create_vehicle, create_driver


# ── CREATE ────────────────────────────────────────────────────────────────────

def test_create_driver_success(client):
    res = create_driver(client)
    assert res.status_code == 201
    body = res.get_json()
    assert body["name"] == "Ravi Kumar"
    assert body["status"] == "Active"
    assert body["vehicle_id"] is None

def test_create_driver_with_vehicle(client):
    vehicle = create_vehicle(client).get_json()
    payload = {**DRIVER_1, "vehicle_id": vehicle["id"]}
    res = client.post("/drivers", json=payload)
    assert res.status_code == 201
    assert res.get_json()["vehicle_id"] == vehicle["id"]

def test_create_driver_with_nonexistent_vehicle(client):
    payload = {**DRIVER_1, "vehicle_id": 9999}
    res = client.post("/drivers", json=payload)
    assert res.status_code == 404

def test_create_driver_missing_name(client):
    res = client.post("/drivers", json={"license_number": "DL-2019-0012345"})
    assert res.status_code == 400

def test_create_driver_duplicate_license(client):
    create_driver(client)
    res = create_driver(client)
    assert res.status_code == 409

def test_create_driver_invalid_status(client):
    payload = {**DRIVER_1, "status": "OnLeave"}
    res = client.post("/drivers", json=payload)
    assert res.status_code == 400


# ── READ ALL ──────────────────────────────────────────────────────────────────

def test_get_all_drivers_empty(client):
    res = client.get("/drivers")
    assert res.status_code == 200
    assert res.get_json() == []

def test_get_all_drivers(client):
    create_driver(client, DRIVER_1)
    create_driver(client, DRIVER_2)
    res = client.get("/drivers")
    assert len(res.get_json()) == 2


# ── READ SINGLE ───────────────────────────────────────────────────────────────

def test_get_single_driver_success(client):
    created = create_driver(client).get_json()
    res = client.get(f"/drivers/{created['id']}")
    assert res.status_code == 200
    assert res.get_json()["license_number"] == created["license_number"]

def test_get_single_driver_not_found(client):
    res = client.get("/drivers/9999")
    assert res.status_code == 404


# ── UPDATE ────────────────────────────────────────────────────────────────────

def test_update_driver_status(client):
    created = create_driver(client).get_json()
    res = client.put(f"/drivers/{created['id']}", json={"status": "Inactive"})
    assert res.status_code == 200
    assert res.get_json()["status"] == "Inactive"

def test_update_driver_assign_vehicle(client):
    vehicle = create_vehicle(client).get_json()
    driver  = create_driver(client).get_json()
    res = client.put(f"/drivers/{driver['id']}", json={"vehicle_id": vehicle["id"]})
    assert res.status_code == 200
    assert res.get_json()["vehicle_id"] == vehicle["id"]

def test_update_driver_not_found(client):
    res = client.put("/drivers/9999", json={"status": "Active"})
    assert res.status_code == 404


# ── DELETE ────────────────────────────────────────────────────────────────────

def test_delete_driver_success(client):
    created = create_driver(client).get_json()
    res = client.delete(f"/drivers/{created['id']}")
    assert res.status_code == 200
    assert client.get(f"/drivers/{created['id']}").status_code == 404

def test_delete_driver_not_found(client):
    res = client.delete("/drivers/9999")
    assert res.status_code == 404
