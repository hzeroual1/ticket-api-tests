from datetime import datetime
from uuid import uuid4

import allure
import pytest

from framework.factories import booking_payload

pytestmark = allure.feature("Cancellation")


def test_cancel_marks_booking_cancelled(api, booking):
    response = api.cancel(booking["id"])

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "cancelled"
    assert datetime.fromisoformat(body["cancelled_at"]) >= datetime.fromisoformat(
        booking["created_at"]
    )


def test_cancelled_status_is_persisted(api, booking):
    api.cancel(booking["id"])
    assert api.get_booking(booking["id"]).json()["status"] == "cancelled"


def test_cancel_releases_seats(api, event, booking):
    api.cancel(booking["id"])
    assert api.get_event(event["id"]).json()["available"] == event["capacity"]


def test_released_seats_can_be_booked_again(api, create_event, create_booking):
    event = create_event(capacity=2)
    first = create_booking(event["id"], quantity=2)
    api.cancel(first["id"])
    assert api.book(event["id"], booking_payload(quantity=2)).status_code == 201


@pytest.mark.negative
def test_cancel_twice_returns_409_and_does_not_release_twice(api, event, booking):
    api.cancel(booking["id"])
    response = api.cancel(booking["id"])

    assert response.status_code == 409
    assert api.get_event(event["id"]).json()["tickets_sold"] == 0


@pytest.mark.negative
def test_cancel_unknown_booking_returns_404(api):
    assert api.cancel(str(uuid4())).status_code == 404
