from uuid import uuid4

import allure
import pytest

from framework.factories import booking_payload

pytestmark = allure.feature("Bookings")


def test_booking_is_confirmed(api, event):
    payload = booking_payload(quantity=3)
    response = api.book(event["id"], payload)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "confirmed"
    assert body["event_id"] == event["id"]
    assert body["customer_email"] == payload["customer_email"]
    assert body["quantity"] == 3
    assert body["cancelled_at"] is None


def test_total_is_quantity_times_price(create_event, create_booking):
    event = create_event(price_cents=1999)
    assert create_booking(event["id"], quantity=4)["total_cents"] == 4 * 1999


def test_free_event_costs_nothing(create_event, create_booking):
    event = create_event(price_cents=0)
    assert create_booking(event["id"], quantity=2)["total_cents"] == 0


def test_booking_reduces_availability(api, event, create_booking):
    create_booking(event["id"], quantity=3)
    after = api.get_event(event["id"]).json()
    assert after["tickets_sold"] == 3
    assert after["available"] == event["capacity"] - 3


def test_multiple_bookings_add_up(api, event, create_booking):
    for quantity in (1, 2, 3):
        create_booking(event["id"], quantity=quantity)
    assert api.get_event(event["id"]).json()["tickets_sold"] == 6


def test_get_booking_by_id(api, booking):
    response = api.get_booking(booking["id"])
    assert response.status_code == 200
    assert response.json() == booking


def test_booking_the_last_seats_sells_out(api, create_event, create_booking):
    event = create_event(capacity=5)
    create_booking(event["id"], quantity=5)
    assert api.get_event(event["id"]).json()["available"] == 0


@pytest.mark.negative
def test_overbooking_is_rejected_and_state_unchanged(api, create_event, create_booking):
    event = create_event(capacity=5)
    create_booking(event["id"], quantity=4)

    response = api.book(event["id"], booking_payload(quantity=2))

    assert response.status_code == 409
    assert "Only 1 tickets left" in response.json()["detail"]
    assert api.get_event(event["id"]).json()["tickets_sold"] == 4


@pytest.mark.negative
def test_booking_sold_out_event_is_rejected(api, create_event, create_booking):
    event = create_event(capacity=1)
    create_booking(event["id"], quantity=1)
    assert api.book(event["id"], booking_payload()).status_code == 409


@pytest.mark.negative
def test_booking_unknown_event_returns_404(api):
    assert api.book(str(uuid4()), booking_payload()).status_code == 404


@pytest.mark.negative
def test_unknown_booking_returns_404(api):
    assert api.get_booking(str(uuid4())).status_code == 404
