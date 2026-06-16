from flask import Blueprint, request
from ..database import get_connection
from ..helpers import rows_to_list, row_to_dict, success, error

bp = Blueprint("customers", __name__, url_prefix="/customers")


@bp.route("", methods=["GET"])
def get_all():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM customers").fetchall()
    conn.close()
    return success(rows_to_list(rows))


@bp.route("/<int:customer_id>", methods=["GET"])
def get_one(customer_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    conn.close()
    if not row:
        return error("Customer not found", 404)
    return success(row_to_dict(row))


@bp.route("", methods=["POST"])
def create():
    data = request.get_json()
    required = ["name", "email", "delivery_address"]
    for field in required:
        if not data or field not in data:
            return error(f"Missing required field: {field}", 400)

    try:
        conn = get_connection()
        cursor = conn.execute(
            "INSERT INTO customers (name, email, delivery_address) VALUES (?, ?, ?)",
            (data["name"], data["email"], data["delivery_address"])
        )
        conn.commit()
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM customers WHERE id = ?", (new_id,)).fetchone()
        conn.close()
        return success(row_to_dict(row), 201)
    except Exception as e:
        return error(str(e), 409)


@bp.route("/<int:customer_id>", methods=["PUT"])
def update(customer_id):
    data = request.get_json()
    conn = get_connection()
    existing = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Customer not found", 404)

    name             = data.get("name",             existing["name"])
    email            = data.get("email",            existing["email"])
    delivery_address = data.get("delivery_address", existing["delivery_address"])

    conn.execute(
        "UPDATE customers SET name=?, email=?, delivery_address=? WHERE id=?",
        (name, email, delivery_address, customer_id)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    conn.close()
    return success(row_to_dict(row))


@bp.route("/<int:customer_id>", methods=["DELETE"])
def delete(customer_id):
    conn = get_connection()
    existing = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Customer not found", 404)
    conn.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
    conn.commit()
    conn.close()
    return success({"message": f"Customer {customer_id} deleted successfully"})
