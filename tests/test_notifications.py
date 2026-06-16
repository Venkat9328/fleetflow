"""
Tests for /notifications endpoint
Covers: Create, Read All, Read Single, Update, Delete
Plus:   Notification for nonexistent delivery, invalid type/sent_status
"""
from .test_data import (
    NOTIFICATION_MANUAL, create_driver, create_customer,
    create_delivery, create_notification
)


def setup_delivery(client):
    """Helper: creates driver, customer, delivery and returns delivery_id."""
    driver   = create_driver(client).get_json()
    customer = create_customer(client).get_json()
    delivery = create_delivery(client, driver["id"], customer["id"]).get_json()
    return delivery["id"]


# ── CREATE ────────────────────────────────────────────────────────────────────

def test_create_notification_success(client):
    delivery_id = setup_delivery(client)
    res = create_notification(client, delivery_id)
    assert res.status_code == 201
    body = res.get_json()
    assert body["delivery_id"] == delivery_id
    assert body["type"] == "SMS"
    assert body["sent_status"] == "Pending"

def test_create_notification_nonexistent_delivery(client):
    res = client.post("/notifications", json={
        **NOTIFICATION_MANUAL,
        "delivery_id": 9999
    })
    assert res.status_code == 404

def test_create_notification_missing_message(client):
    delivery_id = setup_delivery(client)
    res = client.post("/notifications", json={"delivery_id": delivery_id, "type": "Email"})
    assert res.status_code == 400

def test_create_notification_invalid_type(client):
    delivery_id = setup_delivery(client)
    res = client.post("/notifications", json={
        "delivery_id": delivery_id,
        "message": "Test",
        "type": "WhatsApp"
    })
    assert res.status_code == 400

def test_create_notification_invalid_sent_status(client):
    delivery_id = setup_delivery(client)
    res = client.post("/notifications", json={
        "delivery_id": delivery_id,
        "message": "Test",
        "sent_status": "Bounced"
    })
    assert res.status_code == 400


# ── READ ALL ──────────────────────────────────────────────────────────────────

def test_get_all_notifications_includes_auto(client):
    """Auto notification from delivery creation should appear here."""
    delivery_id = setup_delivery(client)
    res = client.get("/notifications")
    assert res.status_code == 200
    # At least the auto-created one exists
    assert len(res.get_json()) >= 1

def test_get_all_notifications_after_manual_create(client):
    delivery_id = setup_delivery(client)
    create_notification(client, delivery_id)
    res = client.get("/notifications")
    # 1 auto + 1 manual = 2
    assert len(res.get_json()) >= 2


# ── READ SINGLE ───────────────────────────────────────────────────────────────

def test_get_single_notification_success(client):
    delivery_id = setup_delivery(client)
    created = create_notification(client, delivery_id).get_json()
    res = client.get(f"/notifications/{created['id']}")
    assert res.status_code == 200
    assert res.get_json()["message"] == created["message"]

def test_get_single_notification_not_found(client):
    res = client.get("/notifications/9999")
    assert res.status_code == 404


# ── UPDATE ────────────────────────────────────────────────────────────────────

def test_update_notification_mark_sent(client):
    delivery_id = setup_delivery(client)
    created = create_notification(client, delivery_id).get_json()
    res = client.put(f"/notifications/{created['id']}", json={"sent_status": "Sent"})
    assert res.status_code == 200
    assert res.get_json()["sent_status"] == "Sent"

def test_update_notification_change_type(client):
    delivery_id = setup_delivery(client)
    created = create_notification(client, delivery_id).get_json()
    res = client.put(f"/notifications/{created['id']}", json={"type": "Email"})
    assert res.status_code == 200
    assert res.get_json()["type"] == "Email"

def test_update_notification_invalid_type(client):
    delivery_id = setup_delivery(client)
    created = create_notification(client, delivery_id).get_json()
    res = client.put(f"/notifications/{created['id']}", json={"type": "Push"})
    assert res.status_code == 400

def test_update_notification_not_found(client):
    res = client.put("/notifications/9999", json={"sent_status": "Sent"})
    assert res.status_code == 404


# ── DELETE ────────────────────────────────────────────────────────────────────

def test_delete_notification_success(client):
    delivery_id = setup_delivery(client)
    created = create_notification(client, delivery_id).get_json()
    res = client.delete(f"/notifications/{created['id']}")
    assert res.status_code == 200
    assert client.get(f"/notifications/{created['id']}").status_code == 404

def test_delete_notification_not_found(client):
    res = client.delete("/notifications/9999")
    assert res.status_code == 404
