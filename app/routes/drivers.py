from flask import Blueprint, request
from ..database import get_connection
from ..helpers import rows_to_list, row_to_dict, success, error

bp = Blueprint("drivers", __name__, url_prefix="/drivers")


@bp.route("", methods=["GET"])
def get_all():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM drivers").fetchall()
    conn.close()
    return success(rows_to_list(rows))


@bp.route("/<int:driver_id>", methods=["GET"])
def get_one(driver_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM drivers WHERE id = ?", (driver_id,)).fetchone()
    conn.close()
    if not row:
        return error("Driver not found", 404)
    return success(row_to_dict(row))


@bp.route("", methods=["POST"])
def create():
    data = request.get_json()
    required = ["name", "license_number"]
    for field in required:
        if not data or field not in data:
            return error(f"Missing required field: {field}", 400)

    status     = data.get("status", "Active")
    vehicle_id = data.get("vehicle_id", None)

    if status not in ("Active", "Inactive"):
        return error("status must be 'Active' or 'Inactive'", 400)

    # If vehicle_id is supplied, make sure the vehicle actually exists
    if vehicle_id is not None:
        conn = get_connection()
        v = conn.execute("SELECT id FROM vehicles WHERE id = ?", (vehicle_id,)).fetchone()
        conn.close()
        if not v:
            return error(f"Vehicle with id {vehicle_id} does not exist", 404)

    try:
        conn = get_connection()
        cursor = conn.execute(
            "INSERT INTO drivers (name, license_number, status, vehicle_id) VALUES (?, ?, ?, ?)",
            (data["name"], data["license_number"], status, vehicle_id)
        )
        conn.commit()
        new_id = cursor.lastrowid
        row = conn.execute("SELECT * FROM drivers WHERE id = ?", (new_id,)).fetchone()
        conn.close()
        return success(row_to_dict(row), 201)
    except Exception as e:
        return error(str(e), 409)


@bp.route("/<int:driver_id>", methods=["PUT"])
def update(driver_id):
    data = request.get_json()
    conn = get_connection()
    existing = conn.execute("SELECT * FROM drivers WHERE id = ?", (driver_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Driver not found", 404)

    name           = data.get("name",           existing["name"])
    license_number = data.get("license_number", existing["license_number"])
    status         = data.get("status",         existing["status"])
    vehicle_id     = data.get("vehicle_id",     existing["vehicle_id"])

    if status not in ("Active", "Inactive"):
        conn.close()
        return error("status must be 'Active' or 'Inactive'", 400)

    conn.execute(
        "UPDATE drivers SET name=?, license_number=?, status=?, vehicle_id=? WHERE id=?",
        (name, license_number, status, vehicle_id, driver_id)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM drivers WHERE id = ?", (driver_id,)).fetchone()
    conn.close()
    return success(row_to_dict(row))


@bp.route("/<int:driver_id>", methods=["DELETE"])
def delete(driver_id):
    conn = get_connection()
    existing = conn.execute("SELECT * FROM drivers WHERE id = ?", (driver_id,)).fetchone()
    if not existing:
        conn.close()
        return error("Driver not found", 404)
    conn.execute("DELETE FROM drivers WHERE id = ?", (driver_id,))
    conn.commit()
    conn.close()
    return success({"message": f"Driver {driver_id} deleted successfully"})
