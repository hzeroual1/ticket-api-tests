"""Consumer-side contract tests: every response must match framework/schemas.py exactly."""

from uuid import uuid4

import allure
import pytest

from framework.factories import event_payload
from framework.schemas import (
    BookingSchema,
    ErrorSchema,
    EventSchema,
    HealthSchema,
    ValidationErrorSchema,
)

pytestmark = [pytest.mark.contract, allure.feature("Contract")]


def test_health_contract(api):
    HealthSchema.model_validate(api.health().json())


def test_event_contract(event):
    parsed = EventSchema.model_validate(event)
    assert parsed.available == parsed.capacity - parsed.tickets_sold


def test_event_list_contract(api, event):
    for item in api.list_events().json():
        EventSchema.model_validate(item)


def test_booking_contract(booking):
    parsed = BookingSchema.model_validate(booking)
    assert parsed.status == "confirmed"
    assert parsed.cancelled_at is None


def test_cancelled_booking_contract(api, booking):
    parsed = BookingSchema.model_validate(api.cancel(booking["id"]).json())
    assert parsed.cancelled_at is not None


@pytest.mark.parametrize(
    "call",
    [
        lambda api: api.get_event(str(uuid4())),
        lambda api: api.cancel(str(uuid4())),
    ],
    ids=["404", "404 cancel"],
)
def test_error_contract(api, call):
    ErrorSchema.model_validate(call(api).json())


def test_conflict_error_contract(api, booking):
    api.cancel(booking["id"])
    response = api.cancel(booking["id"])
    assert response.status_code == 409
    ErrorSchema.model_validate(response.json())


def test_validation_error_contract(api):
    response = api.create_event(event_payload(capacity=0))
    ValidationErrorSchema.model_validate(response.json())


def test_openapi_publishes_all_endpoints(api):
    paths = api.openapi().json()["paths"]
    assert set(paths) >= {
        "/health",
        "/events",
        "/events/{event_id}",
        "/events/{event_id}/bookings",
        "/bookings/{booking_id}",
        "/bookings/{booking_id}/cancel",
    }
