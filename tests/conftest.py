import pytest
import sys
import os
import tempfile

# Make sure Python can find the app package
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import app.database as db_module
from app import create_app


@pytest.fixture(scope="function")
def client(tmp_path):
    """
    Each test gets its own isolated SQLite database file (via tmp_path).
    This avoids any DB lock issues between tests running sequentially.
    """
    test_db = str(tmp_path / "test_fleetflow.db")
    # Point the db module at our temporary file for this test
    db_module.DB_PATH = test_db

    flask_app = create_app()
    flask_app.config["TESTING"] = True

    with flask_app.app_context():
        db_module.init_db()

    with flask_app.test_client() as client:
        yield client
