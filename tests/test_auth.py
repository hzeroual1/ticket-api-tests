from uuid import uuid4

import allure
import pytest

from framework.factories import booking_payload, event_payload

pytestmark = [pytest.mark.negative, allure.feature("Authentication")]

ID = str(uuid4())
PROTECTED = [
    ("POST", "/events", event_payload()),
    ("GET", "/events", None),
    ("GET", f"/events/{ID}", None),
    ("POST", f"/events/{ID}/bookings", booking_payload()),
    ("GET", f"/bookings/{ID}", None),
    ("POST", f"/bookings/{ID}/cancel", None),
]


@pytest.mark.parametrize(
    ("method", "path", "body"),
    PROTECTED,
    ids=[f"{m} {p.replace(ID, '{id}')}" for m, p, _ in PROTECTED],
)
def test_missing_api_key_returns_401(anonymous_api, method, path, body):
    response = anonymous_api.request(method, path, json=body)
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "ApiKey"


@pytest.mark.parametrize("key", ["wrong-key", "", "LOCAL-DEV-KEY"], ids=["wrong", "empty", "case"])
def test_invalid_api_key_returns_401(anonymous_api, key):
    response = anonymous_api.request("GET", "/events", headers={"X-API-Key": key})
    assert response.status_code == 401


def test_rejected_request_changes_nothing(api, anonymous_api, event):
    anonymous_api.book(event["id"], booking_payload())
    assert api.get_event(event["id"]).json()["tickets_sold"] == 0


def test_health_is_public(anonymous_api):
    assert anonymous_api.health().status_code == 200
