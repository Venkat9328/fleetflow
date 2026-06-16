from flask import jsonify


def row_to_dict(row):
    """Convert a sqlite3.Row object into a plain Python dict."""
    return dict(row) if row else None


def rows_to_list(rows):
    """Convert a list of sqlite3.Row objects into a list of dicts."""
    return [dict(r) for r in rows]


def success(data, status_code=200):
    return jsonify(data), status_code


def error(message, status_code=400):
    return jsonify({"error": message}), status_code
