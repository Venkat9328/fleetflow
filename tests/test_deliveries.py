"""
Tests for /deliveries endpoint
Covers: Create, Read All, Read Single, Update, Delete
Plus:   Invalid driver_id, invalid customer_id, invalid status,
        Auto-notification created on delivery creation (relational test)
"""
from .test_data import (
    DELIVERY_1, create_vehicle, create_driver,
    create_customer, create_delivery
)


def setup_driver_and_customer(client):
    """Helper: returns (driver_id, customer_id) after creating both."""
    driver   = create_driver(client).get_json()
    customer = create_customer(client).get_json()
    return driver["id"], customer["id"]


# ── CREATE ────────────────────────────────────────────────────────────────────

def test_create_delivery_success(client):
    d_id, c_id = setup_driver_and_customer(client)
    res = create_delivery(client, d_id, c_id)
    assert res.status_code == 201
    body = res.get_json()
    assert body["driver_id"] == d_id
    assert body["customer_id"] == c_id
    assert body["status"] == "Pending"

def test_create_delivery_nonexistent_driver(client):
    customer = create_customer(client).get_json()
    res = create_delivery(client, driver_id=9999, customer_id=customer["id"])
    assert res.status_code == 404
    assert "Driver" in res.get_json()["error"]

def test_create_delivery_nonexistent_customer(client):
    driver = create_driver(client).get_json()
    res = create_delivery(client, driver_id=driver["id"], customer_id=9999)
    assert res.status_code == 404
    assert "Customer" in res.get_json()["error"]

def test_create_delivery_missing_field(client):
    d_id, c_id = setup_driver_and_customer(client)
    # delivery_date is missing
    res = client.post("/deliveries", json={
        "driver_id": d_id, "customer_id": c_id, "package_weight_kg": 10
    })
    assert res.status_code == 400

def test_create_delivery_invalid_status(client):
    d_id, c_id = setup_driver_and_customer(client)
    payload = {**DELIVERY_1, "driver_id": d_id, "customer_id": c_id, "status": "Lost"}
    res = client.post("/deliveries", json=payload)
    assert res.status_code == 400


# ── RELATIONAL: Auto-notification ─────────────────────────────────────────────

def test_delivery_creation_auto_creates_notification(client):
    """
    When a new delivery is created, the system must automatically
    create a pending Email notification for it. This verifies that
    relational business logic is wired correctly.
    """
    d_id, c_id = setup_driver_and_customer(client)
    delivery = create_delivery(client, d_id, c_id).get_json()

    notifs = client.get("/notifications").get_json()
    # At least one notification must exist and point to our new delivery
    delivery_notifs = [n for n in notifs if n["delivery_id"] == delivery["id"]]
    assert len(delivery_notifs) >= 1
    assert delivery_notifs[0]["sent_status"] == "Pending"
    assert delivery_notifs[0]["type"] == "Email"


# ── READ ALL ──────────────────────────────────────────────────────────────────

def test_get_all_deliveries_empty(client):
    res = client.get("/deliveries")
    assert res.status_code == 200
    assert res.get_json() == []

def test_get_all_deliveries(client):
    d_id, c_id = setup_driver_and_customer(client)
    create_delivery(client, d_id, c_id)
    create_delivery(client, d_id, c_id)
    res = client.get("/deliveries")
    assert len(res.get_json()) == 2


# ── READ SINGLE ───────────────────────────────────────────────────────────────

def test_get_single_delivery_success(client):
    d_id, c_id = setup_driver_and_customer(client)
    created = create_delivery(client, d_id, c_id).get_json()
    res = client.get(f"/deliveries/{created['id']}")
    assert res.status_code == 200
    assert res.get_json()["package_weight_kg"] == 12.5

def test_get_single_delivery_not_found(client):
    res = client.get("/deliveries/9999")
    assert res.status_code == 404


# ── UPDATE ────────────────────────────────────────────────────────────────────

def test_update_delivery_status_to_intransit(client):
    d_id, c_id = setup_driver_and_customer(client)
    created = create_delivery(client, d_id, c_id).get_json()
    res = client.put(f"/deliveries/{created['id']}", json={"status": "InTransit"})
    assert res.status_code == 200
    assert res.get_json()["status"] == "InTransit"

def test_update_delivery_status_to_delivered(client):
    d_id, c_id = setup_driver_and_customer(client)
    created = create_delivery(client, d_id, c_id).get_json()
    res = client.put(f"/deliveries/{created['id']}", json={"status": "Delivered"})
    assert res.status_code == 200
    assert res.get_json()["status"] == "Delivered"

def test_update_delivery_invalid_status(client):
    d_id, c_id = setup_driver_and_customer(client)
    created = create_delivery(client, d_id, c_id).get_json()
    res = client.put(f"/deliveries/{created['id']}", json={"status": "Cancelled"})
    assert res.status_code == 400

def test_update_delivery_not_found(client):
    res = client.put("/deliveries/9999", json={"status": "Delivered"})
    assert res.status_code == 404


# ── DELETE ────────────────────────────────────────────────────────────────────

def test_delete_delivery_success(client):
    d_id, c_id = setup_driver_and_customer(client)
    created = create_delivery(client, d_id, c_id).get_json()
    res = client.delete(f"/deliveries/{created['id']}")
    assert res.status_code == 200
    assert client.get(f"/deliveries/{created['id']}").status_code == 404

def test_delete_delivery_not_found(client):
    res = client.delete("/deliveries/9999")
    assert res.status_code == 404
