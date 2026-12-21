import time
from collections.abc import Callable
from typing import Any

import pytest
import requests

from framework.client import TicketApiClient
from framework.config import Settings
from framework.factories import booking_payload, event_payload


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings.from_env()


@pytest.fixture(scope="session")
def api(settings: Settings) -> TicketApiClient:
    """Authenticated client. Waits for the API to come up, so CI can start the server and
    the tests in the same step."""
    client = TicketApiClient(settings.base_url, settings.api_key, settings.timeout)
    deadline = time.monotonic() + settings.startup_wait
    while True:
        try:
            if client.session.get(f"{settings.base_url}/health", timeout=2).ok:
                return client
        except requests.ConnectionError:
            pass
        if time.monotonic() > deadline:
            pytest.exit(f"API not reachable at {settings.base_url}", returncode=3)
        time.sleep(0.5)


@pytest.fixture
def anonymous_api(api: TicketApiClient, settings: Settings) -> TicketApiClient:
    return TicketApiClient(settings.base_url, api_key=None, timeout=settings.timeout)


@pytest.fixture
def create_event(api: TicketApiClient) -> Callable[..., dict[str, Any]]:
    def _create(**overrides: Any) -> dict[str, Any]:
        response = api.create_event(event_payload(**overrides))
        assert response.status_code == 201, response.text
        return response.json()

    return _create


@pytest.fixture
def event(create_event) -> dict[str, Any]:
    """A fresh event with 10 seats."""
    return create_event(capacity=10)


@pytest.fixture
def create_booking(api: TicketApiClient) -> Callable[..., dict[str, Any]]:
    def _book(event_id: str, **overrides: Any) -> dict[str, Any]:
        response = api.book(event_id, booking_payload(**overrides))
        assert response.status_code == 201, response.text
        return response.json()

    return _book


@pytest.fixture
def booking(event, create_booking) -> dict[str, Any]:
    return create_booking(event["id"], quantity=2)
