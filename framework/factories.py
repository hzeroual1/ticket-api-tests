"""Test data factories. Each call returns fresh, realistic data, so tests never depend on
fixed IDs or on data another test created. Override any field by keyword."""

import random
from datetime import UTC, datetime, timedelta
from typing import Any

from faker import Faker

fake = Faker()


def future(days: int | None = None) -> str:
    days = days if days is not None else random.randint(7, 180)
    return (datetime.now(UTC) + timedelta(days=days)).replace(microsecond=0).isoformat()


def event_payload(**overrides: Any) -> dict[str, Any]:
    payload = {
        "name": f"{fake.catch_phrase()} Live",
        "venue": f"{fake.city()} Arena",
        "starts_at": future(),
        "capacity": 100,
        "price_cents": random.randint(1000, 15000),
    }
    payload.update(overrides)
    return payload


def booking_payload(**overrides: Any) -> dict[str, Any]:
    payload = {
        "customer_email": f"{fake.user_name()}.{fake.uuid4()[:8]}@example.com",
        "quantity": 1,
    }
    payload.update(overrides)
    return payload
