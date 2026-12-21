"""Where the tests point. Everything comes from environment variables so the same suite runs
against a local server, the dev stage on AWS (project 2) or a Kubernetes namespace (project 3)."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    base_url: str
    api_key: str
    timeout: float
    startup_wait: float

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            base_url=os.environ.get("BASE_URL", "http://127.0.0.1:8000").rstrip("/"),
            api_key=os.environ.get("API_KEY", "local-dev-key"),
            timeout=float(os.environ.get("REQUEST_TIMEOUT", "10")),
            startup_wait=float(os.environ.get("STARTUP_WAIT", "30")),
        )
