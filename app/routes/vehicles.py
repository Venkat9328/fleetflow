from flask import Blueprint, request
from ..database import get_connection
from ..helpers import rows_to_list, row_to_dict, success, error

bp = Blueprint("vehicles", __name__, url_prefix="/vehicles")


@bp.route("", methods=["GET"])
def get_all():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM vehicles").fetchall()
    conn.close()
    return success(rows_to_list(rows))


@bp.route("/<int:vehicle_id>", methods=["GET"])
def get_one(vehicle_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM vehicles WHERE id = ?", (vehicle_id,)).fetchone()
    conn.close()
    if not row:
        return error("Vehicle not found", 404)
    return success(row_to_dict(row))


@bp.route("", methods=["POST"])
def create():
    data = request.get_json()
    required = ["make_model", "plate_number", "capacity_kg"]
    for field in required:
        if not data or field not in data:
            return error(f"Missing required field: {field}", 400)

    status = data.get("status", "Available")
    if status not in ("Available", "InService"):
        return error("status must be 'Available' or 'InService'", 400)

    try:
        conn = get_connection()
        cursor = conn.execute(
            "INSERT INTO vehicles (make_model, plate_number, capacity_kg, status) VALUES (?, ?, ?, ?)",
            (data["make_model"], data["plate_number"], data["capacity_kg"], status)
        )
        conn.commit()
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM vehicles WHERE id = ?", (new_id,)).fetchone()
        conn.close()
        return success(row_to_dict(row), 201)
    except Exception as e:
        return error(str(e), 409)


@bp.route("/<int:vehicle_id>", methods=["PUT"])
def update(vehicle_id):
    data = request.get_json()
    conn = get_connection()
    existing = conn.execute("SELECT * FROM vehicles WHERE id = ?", (vehicle_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Vehicle not found", 404)

    make_model   = data.get("make_model",   existing["make_model"])
    plate_number = data.get("plate_number", existing["plate_number"])
    capacity_kg  = data.get("capacity_kg",  existing["capacity_kg"])
    status       = data.get("status",       existing["status"])

    if status not in ("Available", "InService"):
        conn.close()
        return error("status must be 'Available' or 'InService'", 400)

    conn.execute(
        "UPDATE vehicles SET make_model=?, plate_number=?, capacity_kg=?, status=? WHERE id=?",
        (make_model, plate_number, capacity_kg, status, vehicle_id)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM vehicles WHERE id = ?", (vehicle_id,)).fetchone()
    conn.close()
    return success(row_to_dict(row))


@bp.route("/<int:vehicle_id>", methods=["DELETE"])
def delete(vehicle_id):
    conn = get_connection()
    existing = conn.execute("SELECT * FROM vehicles WHERE id = ?", (vehicle_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Vehicle not found", 404)
    conn.execute("DELETE FROM vehicles WHERE id = ?", (vehicle_id,))
    conn.commit()
    conn.close()
    return success({"message": f"Vehicle {vehicle_id} deleted successfully"})
