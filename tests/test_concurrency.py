"""A presale rush: many buyers hit the same small event at once."""

from concurrent.futures import ThreadPoolExecutor

import allure
import pytest

from framework.client import TicketApiClient
from framework.factories import booking_payload

pytestmark = [pytest.mark.concurrency, allure.feature("Concurrency")]

CAPACITY = 5
BUYERS = 25


def test_parallel_bookings_never_oversell(api, settings, create_event):
    event = create_event(capacity=CAPACITY)

    def buy(_: int) -> int:
        # One session per thread: requests.Session is not thread-safe.
        client = TicketApiClient(settings.base_url, settings.api_key, settings.timeout)
        return client.book(event["id"], booking_payload(quantity=1)).status_code

    with ThreadPoolExecutor(max_workers=BUYERS) as pool:
        codes = list(pool.map(buy, range(BUYERS)))

    assert codes.count(201) == CAPACITY
    assert codes.count(409) == BUYERS - CAPACITY
    final = api.get_event(event["id"]).json()
    assert final["tickets_sold"] == CAPACITY
    assert final["available"] == 0
