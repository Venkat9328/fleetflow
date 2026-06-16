# FleetFlow — Logistics Management API & Test Suite

A mock backend and integration test suite for the FleetFlow logistics platform.  
Built with **Flask** (mock API) + **SQLite raw SQL** (storage) + **pytest** (tests).

---

## Project Structure

```
fleetflow/
├── app/
│   ├── __init__.py          # App factory
│   ├── database.py          # SQLite setup, connection helper, reset utility
│   ├── helpers.py           # Shared response helpers (success/error/row_to_dict)
│   └── routes/
│       ├── vehicles.py
│       ├── drivers.py
│       ├── customers.py
│       ├── deliveries.py
│       └── notifications.py
├── tests/
│   ├── conftest.py          # Pytest fixtures — fresh DB per test
│   ├── test_data.py         # Shared sample payloads and shortcut helpers
│   ├── test_vehicles.py
│   ├── test_drivers.py
│   ├── test_customers.py
│   ├── test_deliveries.py
│   └── test_notifications.py
├── run.py                   # Start the Flask server
├── run_tests.sh             # One-command test runner
├── requirements.txt
└── README.md
```

---

## Prerequisites

- Python 3.8+
- pip

---

## Setup

```bash
# Clone / navigate into the project folder
cd fleetflow

# Install dependencies
pip install -r requirements.txt
```

---

## Launching the Mock API

```bash
python run.py
```

The server starts at `http://127.0.0.1:5000`.

Available endpoints:

| Resource      | Base URL           |
|---------------|--------------------|
| Vehicles      | /vehicles          |
| Drivers       | /drivers           |
| Customers     | /customers         |
| Deliveries    | /deliveries        |
| Notifications | /notifications     |

Each resource supports: `GET /`, `GET /<id>`, `POST /`, `PUT /<id>`, `DELETE /<id>`

---

## Running the Test Suite

### Run ALL tests (72 tests across 5 resources):
```bash
./run_tests.sh
```

### Run tests for a specific resource:
```bash
./run_tests.sh vehicles
./run_tests.sh drivers
./run_tests.sh customers
./run_tests.sh deliveries
./run_tests.sh notifications
```

### Or run directly via pytest:
```bash
pytest tests/ -v
pytest tests/test_deliveries.py -v
```

---

## Test Coverage

| Resource      | Tests | Covers |
|---------------|-------|--------|
| Vehicles      | 13    | CRUD + duplicate plate + invalid status |
| Drivers       | 15    | CRUD + FK vehicle check + duplicate license |
| Customers     | 13    | CRUD + duplicate email + missing fields |
| Deliveries    | 15    | CRUD + invalid FK for driver/customer + auto-notification trigger |
| Notifications | 16    | CRUD + invalid type/sent_status + nonexistent delivery |
| **Total**     | **72**| |

### Notable relational test:
`test_delivery_creation_auto_creates_notification` — verifies that creating a delivery automatically generates a pending Email notification, confirming the business logic is wired end-to-end.

---

## Design Decisions

**Why Flask over FastAPI?**  
Flask is simpler to read and explain line by line. Every route is a plain function — no decorators hiding async complexity. This makes it easier to walk through during an interview.

**Why raw SQL over an ORM?**  
Raw SQL makes the schema and queries completely visible. There's no magic — you see exactly what hits the database. It also demonstrates that the developer understands foreign keys, constraints, and joins rather than relying on a tool to handle them.

**Why a temp DB per test (not a shared DB)?**  
SQLite has a single-writer lock. Using a fresh `tmp_path` file per test (via pytest's built-in `tmp_path` fixture) avoids lock contention and guarantees each test starts with zero data — no cleanup step needed.

---

## How AI Was Used

Used Claude and ChatGPT as a pair-programmer:
- Drafted the SQLite schema and asked AI to spot missing constraints
- Asked for common pytest fixture patterns for Flask
- Used AI to suggest edge cases (duplicate unique fields, FK violations, missing required fields)
- Debugged the SQLite lock error with AI assistance — it pointed to the `executescript` behavior with open connections

All code was reviewed, understood, and modified by hand before committing.
