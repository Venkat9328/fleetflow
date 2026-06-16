# FleetFlow - Logistics Management System
# Mock API built with Flask + SQLite (raw SQL)

from flask import Flask
from .database import init_db
from .routes import drivers, vehicles, customers, deliveries, notifications

def create_app():
    app = Flask(__name__)

    # Boot up the database tables when app starts
    with app.app_context():
        init_db()

    # Register all resource blueprints
    app.register_blueprint(drivers.bp)
    app.register_blueprint(vehicles.bp)
    app.register_blueprint(customers.bp)
    app.register_blueprint(deliveries.bp)
    app.register_blueprint(notifications.bp)

    return app
