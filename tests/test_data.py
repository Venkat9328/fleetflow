# Reusable sample payloads for each resource
# Keeping test data separate from test logic makes it easy to update

VEHICLE_1 = {
    "make_model": "Toyota HiAce",
    "plate_number": "KA-01-AB-1234",
    "capacity_kg": 800.0,
    "status": "Available"
}

VEHICLE_2 = {
    "make_model": "Tata Ace",
    "plate_number": "MH-02-CD-5678",
    "capacity_kg": 600.0,
    "status": "InService"
}

DRIVER_1 = {
    "name": "Ravi Kumar",
    "license_number": "DL-2019-0012345",
    "status": "Active"
}

DRIVER_2 = {
    "name": "Suresh Patel",
    "license_number": "MH-2020-0098765",
    "status": "Inactive"
}

CUSTOMER_1 = {
    "name": "Ananya Sharma",
    "email": "ananya.sharma@gmail.com",
    "delivery_address": "12, MG Road, Bengaluru - 560001"
}

CUSTOMER_2 = {
    "name": "Kiran Reddy",
    "email": "kiran.reddy@outlook.com",
    "delivery_address": "45, Banjara Hills, Hyderabad - 500034"
}

DELIVERY_1 = {
    "package_weight_kg": 12.5,
    "status": "Pending",
    "delivery_date": "2025-07-15"
}

NOTIFICATION_MANUAL = {
    "message": "Your package will arrive tomorrow between 10AM and 2PM.",
    "type": "SMS",
    "sent_status": "Pending"
}


# ── Shortcut helpers so test files stay readable ──────────────────────────────

def create_vehicle(client, data=None):
    return client.post("/vehicles", json=data or VEHICLE_1)

def create_driver(client, data=None):
    return client.post("/drivers", json=data or DRIVER_1)

def create_customer(client, data=None):
    return client.post("/customers", json=data or CUSTOMER_1)

def create_delivery(client, driver_id, customer_id, data=None):
    payload = {**(data or DELIVERY_1), "driver_id": driver_id, "customer_id": customer_id}
    return client.post("/deliveries", json=payload)

def create_notification(client, delivery_id, data=None):
    payload = {**(data or NOTIFICATION_MANUAL), "delivery_id": delivery_id}
    return client.post("/notifications", json=payload)
