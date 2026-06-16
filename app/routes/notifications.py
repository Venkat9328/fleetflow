from flask import Blueprint, request
from ..database import get_connection
from ..helpers import rows_to_list, row_to_dict, success, error

bp = Blueprint("notifications", __name__, url_prefix="/notifications")


@bp.route("", methods=["GET"])
def get_all():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM notifications").fetchall()
    conn.close()
    return success(rows_to_list(rows))


@bp.route("/<int:notif_id>", methods=["GET"])
def get_one(notif_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM notifications WHERE id = ?", (notif_id,)).fetchone()
    conn.close()
    if not row:
        return error("Notification not found", 404)
    return success(row_to_dict(row))


@bp.route("", methods=["POST"])
def create():
    data = request.get_json()
    required = ["delivery_id", "message"]
    for field in required:
        if not data or field not in data:
            return error(f"Missing required field: {field}", 400)

    delivery_id = data["delivery_id"]
    conn = get_connection()

    # Delivery must exist before creating a notification for it
    delivery = conn.execute("SELECT id FROM deliveries WHERE id = ?", (delivery_id,)).fetchone()
    if not delivery:
        conn.close()
        return error(f"Delivery with id {delivery_id} does not exist", 404)

    notif_type  = data.get("type", "Email")
    sent_status = data.get("sent_status", "Pending")

    if notif_type not in ("Email", "SMS"):
        conn.close()
        return error("type must be 'Email' or 'SMS'", 400)
    if sent_status not in ("Pending", "Sent"):
        conn.close()
        return error("sent_status must be 'Pending' or 'Sent'", 400)

    cursor = conn.execute(
        "INSERT INTO notifications (delivery_id, message, type, sent_status) VALUES (?, ?, ?, ?)",
        (delivery_id, data["message"], notif_type, sent_status)
    )
    conn.commit()
    new_id = cursor.lastrowid
    row = conn.execute("SELECT * FROM notifications WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return success(row_to_dict(row), 201)


@bp.route("/<int:notif_id>", methods=["PUT"])
def update(notif_id):
    data = request.get_json()
    conn = get_connection()
    existing = conn.execute("SELECT * FROM notifications WHERE id = ?", (notif_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Notification not found", 404)

    delivery_id = data.get("delivery_id", existing["delivery_id"])
    message     = data.get("message",     existing["message"])
    notif_type  = data.get("type",        existing["type"])
    sent_status = data.get("sent_status", existing["sent_status"])

    if notif_type not in ("Email", "SMS"):
        conn.close()
        return error("type must be 'Email' or 'SMS'", 400)
    if sent_status not in ("Pending", "Sent"):
        conn.close()
        return error("sent_status must be 'Pending' or 'Sent'", 400)

    conn.execute(
        "UPDATE notifications SET delivery_id=?, message=?, type=?, sent_status=? WHERE id=?",
        (delivery_id, message, notif_type, sent_status, notif_id)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM notifications WHERE id = ?", (notif_id,)).fetchone()
    conn.close()
    return success(row_to_dict(row))


@bp.route("/<int:notif_id>", methods=["DELETE"])
def delete(notif_id):
    conn = get_connection()
    existing = conn.execute("SELECT * FROM notifications WHERE id = ?", (notif_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Notification not found", 404)
    conn.execute("DELETE FROM notifications WHERE id = ?", (notif_id,))
    conn.commit()
    conn.close()
    return success({"message": f"Notification {notif_id} deleted successfully"})
