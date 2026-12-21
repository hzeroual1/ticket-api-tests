"""A thin client for the Ticket API.

Methods return the raw `requests.Response`, so tests decide what status code they expect.
Every call is recorded as an Allure step with request and response attached."""

import json
from typing import Any

import allure
import requests


class TicketApiClient:
    def __init__(self, base_url: str, api_key: str | None = None, timeout: float = 10) -> None:
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
        if api_key is not None:
            self.session.headers["X-API-Key"] = api_key

    def request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        with allure.step(f"{method} {path}"):
            response = self.session.request(
                method, f"{self.base_url}{path}", timeout=self.timeout, **kwargs
            )
            allure.attach(
                _describe(response),
                name=f"{method} {path} -> {response.status_code}",
                attachment_type=allure.attachment_type.TEXT,
            )
        return response

    # Endpoints

    def health(self) -> requests.Response:
        return self.request("GET", "/health")

    def openapi(self) -> requests.Response:
        return self.request("GET", "/openapi.json")

    def create_event(self, payload: dict[str, Any]) -> requests.Response:
        return self.request("POST", "/events", json=payload)

    def list_events(self) -> requests.Response:
        return self.request("GET", "/events")

    def get_event(self, event_id: str) -> requests.Response:
        return self.request("GET", f"/events/{event_id}")

    def book(self, event_id: str, payload: dict[str, Any]) -> requests.Response:
        return self.request("POST", f"/events/{event_id}/bookings", json=payload)

    def get_booking(self, booking_id: str) -> requests.Response:
        return self.request("GET", f"/bookings/{booking_id}")

    def cancel(self, booking_id: str) -> requests.Response:
        return self.request("POST", f"/bookings/{booking_id}/cancel")


def _describe(response: requests.Response) -> str:
    req = response.request
    body = req.body.decode() if isinstance(req.body, bytes) else req.body
    try:
        resp_body = json.dumps(response.json(), indent=2)
    except ValueError:
        resp_body = response.text
    headers = {k: v for k, v in req.headers.items() if k.lower() != "x-api-key"}
    return (
        f"{req.method} {req.url}\n"
        f"Headers: {headers}\n"
        f"Body: {body or '-'}\n\n"
        f"Status: {response.status_code} ({response.elapsed.total_seconds() * 1000:.0f} ms)\n"
        f"{resp_body}"
    )
