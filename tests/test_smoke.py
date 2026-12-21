import allure
import pytest

from framework.factories import booking_payload, event_payload
from framework.schemas import HealthSchema

pytestmark = [pytest.mark.smoke, allure.feature("Smoke")]


def test_health_is_ok(api):
    response = api.health()
    assert response.status_code == 200
    HealthSchema.model_validate(response.json())


def test_create_book_cancel_happy_path(api):
    event = api.create_event(event_payload(capacity=5)).json()
    booking = api.book(event["id"], booking_payload(quantity=2))
    assert booking.status_code == 201, booking.text

    cancelled = api.cancel(booking.json()["id"])
    assert cancelled.status_code == 200
    assert api.get_event(event["id"]).json()["available"] == 5
