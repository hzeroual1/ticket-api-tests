from datetime import datetime
from uuid import uuid4

import allure
import pytest

from framework.factories import event_payload

pytestmark = allure.feature("Events")


def test_create_event_returns_201_and_echoes_input(api):
    payload = event_payload()
    response = api.create_event(payload)

    assert response.status_code == 201
    body = response.json()
    for field in ("name", "venue", "capacity", "price_cents"):
        assert body[field] == payload[field]
    assert datetime.fromisoformat(body["starts_at"]) == datetime.fromisoformat(payload["starts_at"])


def test_new_event_has_full_availability(create_event):
    event = create_event(capacity=42)
    assert event["tickets_sold"] == 0
    assert event["available"] == 42


def test_event_ids_are_unique(create_event):
    ids = {create_event()["id"] for _ in range(5)}
    assert len(ids) == 5


def test_get_event_by_id(api, event):
    response = api.get_event(event["id"])
    assert response.status_code == 200
    assert response.json() == event


def test_list_contains_created_event(api, event):
    response = api.list_events()
    assert response.status_code == 200
    assert event["id"] in {e["id"] for e in response.json()}


def test_list_is_sorted_by_start_time(api, create_event):
    create_event(starts_at=event_payload()["starts_at"])
    starts = [datetime.fromisoformat(e["starts_at"]) for e in api.list_events().json()]
    assert starts == sorted(starts)


def test_name_whitespace_is_trimmed(create_event):
    assert create_event(name="  Spaced Out  ")["name"] == "Spaced Out"


@pytest.mark.negative
def test_unknown_event_returns_404(api):
    response = api.get_event(str(uuid4()))
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


@pytest.mark.negative
def test_malformed_event_id_returns_422(api):
    assert api.get_event("not-a-uuid").status_code == 422
