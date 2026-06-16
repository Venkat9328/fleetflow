from flask import Blueprint, request
from ..database import get_connection
from ..helpers import rows_to_list, row_to_dict, success, error

bp = Blueprint("deliveries", __name__, url_prefix="/deliveries")


@bp.route("", methods=["GET"])
def get_all():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM deliveries").fetchall()
    conn.close()
    return success(rows_to_list(rows))


@bp.route("/<int:delivery_id>", methods=["GET"])
def get_one(delivery_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM deliveries WHERE id = ?", (delivery_id,)).fetchone()
    conn.close()
    if not row:
        return error("Delivery not found", 404)
    return success(row_to_dict(row))


@bp.route("", methods=["POST"])
def create():
    data = request.get_json()
    required = ["driver_id", "customer_id", "package_weight_kg", "delivery_date"]
    for field in required:
        if not data or field not in data:
            return error(f"Missing required field: {field}", 400)

    driver_id   = data["driver_id"]
    customer_id = data["customer_id"]

    conn = get_connection()

    # Validate driver exists
    driver = conn.execute("SELECT * FROM drivers WHERE id = ?", (driver_id,)).fetchone()
    if not driver:
        conn.close()
        return error(f"Driver with id {driver_id} does not exist", 404)

    # Validate customer exists
    customer = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if not customer:
        conn.close()
        return error(f"Customer with id {customer_id} does not exist", 404)

    status = data.get("status", "Pending")
    if status not in ("Pending", "InTransit", "Delivered"):
        conn.close()
        return error("status must be 'Pending', 'InTransit', or 'Delivered'", 400)

    cursor = conn.execute(
        "INSERT INTO deliveries (driver_id, customer_id, package_weight_kg, status, delivery_date) VALUES (?, ?, ?, ?, ?)",
        (driver_id, customer_id, data["package_weight_kg"], status, data["delivery_date"])
    )
    conn.commit()
    delivery_id = cursor.lastrowid

    # Auto-create a pending notification for this delivery
    auto_message = (
        f"Your delivery #{delivery_id} has been scheduled for {data['delivery_date']}. "
        f"Driver: {driver['name']}. Package weight: {data['package_weight_kg']} kg."
    )
    conn.execute(
        "INSERT INTO notifications (delivery_id, message, type, sent_status) VALUES (?, ?, ?, ?)",
        (delivery_id, auto_message, "Email", "Pending")
    )
    conn.commit()

    row = conn.execute("SELECT * FROM deliveries WHERE id = ?", (delivery_id,)).fetchone()
    conn.close()
    return success(row_to_dict(row), 201)


@bp.route("/<int:delivery_id>", methods=["PUT"])
def update(delivery_id):
    data = request.get_json()
    conn = get_connection()
    existing = conn.execute("SELECT * FROM deliveries WHERE id = ?", (delivery_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Delivery not found", 404)

    driver_id         = data.get("driver_id",         existing["driver_id"])
    customer_id       = data.get("customer_id",       existing["customer_id"])
    package_weight_kg = data.get("package_weight_kg", existing["package_weight_kg"])
    status            = data.get("status",            existing["status"])
    delivery_date     = data.get("delivery_date",     existing["delivery_date"])

    if status not in ("Pending", "InTransit", "Delivered"):
        conn.close()
        return error("status must be 'Pending', 'InTransit', or 'Delivered'", 400)

    conn.execute(
        "UPDATE deliveries SET driver_id=?, customer_id=?, package_weight_kg=?, status=?, delivery_date=? WHERE id=?",
        (driver_id, customer_id, package_weight_kg, status, delivery_date, delivery_id)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM deliveries WHERE id = ?", (delivery_id,)).fetchone()
    conn.close()
    return success(row_to_dict(row))


@bp.route("/<int:delivery_id>", methods=["DELETE"])
def delete(delivery_id):
    conn = get_connection()
    existing = conn.execute("SELECT * FROM deliveries WHERE id = ?", (delivery_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Delivery not found", 404)
    # Remove linked notifications first so FK constraint is satisfied
    conn.execute("DELETE FROM notifications WHERE delivery_id = ?", (delivery_id,))
    conn.execute("DELETE FROM deliveries WHERE id = ?", (delivery_id,))
    conn.commit()
    conn.close()
    return success({"message": f"Delivery {delivery_id} deleted successfully"})
