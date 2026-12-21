"""Input validation: equivalence classes and boundary values for every field."""

from datetime import UTC, datetime, timedelta

import allure
import pytest

from framework.factories import booking_payload, event_payload

pytestmark = allure.feature("Validation")

PAST = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
NAIVE = (datetime.now() + timedelta(days=10)).replace(microsecond=0).isoformat()

INVALID_EVENTS = {
    "capacity zero": {"capacity": 0},
    "capacity negative": {"capacity": -1},
    "capacity above max": {"capacity": 100_001},
    "capacity as string": {"capacity": "100"},
    "capacity as float": {"capacity": 10.5},
    "price negative": {"price_cents": -1},
    "price above max": {"price_cents": 1_000_001},
    "name empty": {"name": ""},
    "name only spaces": {"name": "   "},
    "name too long": {"name": "x" * 121},
    "venue empty": {"venue": ""},
    "starts_at in past": {"starts_at": PAST},
    "starts_at without timezone": {"starts_at": NAIVE},
    "starts_at not a date": {"starts_at": "next friday"},
    "unknown field": {"organiser": "someone"},
}

REQUIRED_EVENT_FIELDS = ["name", "venue", "starts_at", "capacity", "price_cents"]


@pytest.mark.negative
@pytest.mark.parametrize("override", INVALID_EVENTS.values(), ids=INVALID_EVENTS.keys())
def test_invalid_event_returns_422(api, override):
    response = api.create_event(event_payload(**override))
    assert response.status_code == 422, response.text


@pytest.mark.negative
@pytest.mark.parametrize("field", REQUIRED_EVENT_FIELDS)
def test_missing_event_field_returns_422(api, field):
    payload = event_payload()
    del payload[field]
    response = api.create_event(payload)

    assert response.status_code == 422
    assert ["body", field] in [issue["loc"] for issue in response.json()["detail"]]


@pytest.mark.negative
def test_non_json_body_returns_422(api):
    response = api.request(
        "POST", "/events", data="not json", headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422


@pytest.mark.parametrize(
    "override",
    [
        {"capacity": 1},
        {"capacity": 100_000},
        {"price_cents": 0},
        {"price_cents": 1_000_000},
        {"name": "x"},
        {"name": "x" * 120},
    ],
    ids=["capacity min", "capacity max", "price min", "price max", "name min", "name max"],
)
def test_event_boundary_values_are_accepted(api, override):
    assert api.create_event(event_payload(**override)).status_code == 201


INVALID_BOOKINGS = {
    "quantity zero": {"quantity": 0},
    "quantity above max": {"quantity": 11},
    "quantity negative": {"quantity": -1},
    "quantity as string": {"quantity": "2"},
    "email without at": {"customer_email": "fan.example.com"},
    "email without domain": {"customer_email": "fan@"},
    "email empty": {"customer_email": ""},
    "unknown field": {"seat": "A1"},
}


@pytest.mark.negative
@pytest.mark.parametrize("override", INVALID_BOOKINGS.values(), ids=INVALID_BOOKINGS.keys())
def test_invalid_booking_returns_422_and_books_nothing(api, event, override):
    response = api.book(event["id"], booking_payload(**override))

    assert response.status_code == 422, response.text
    assert api.get_event(event["id"]).json()["tickets_sold"] == 0


@pytest.mark.parametrize("quantity", [1, 10], ids=["quantity min", "quantity max"])
def test_booking_quantity_boundaries_are_accepted(api, event, quantity):
    assert api.book(event["id"], booking_payload(quantity=quantity)).status_code == 201
