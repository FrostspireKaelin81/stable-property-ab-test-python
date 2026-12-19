"""Small Infrai REST client used by the property-maintenance example."""

from __future__ import annotations

import os
import time
from typing import Any

import requests


BASE_URL = "https://api.infrai.cc"


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, api_key: str | None = None, session: Any = requests):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.session = session

    def call(self, method: str, path: str, params: dict[str, str] | None = None) -> dict:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        for attempt in range(4):
            response = self.session.request(
                method=method,
                url=f"{BASE_URL}{path}",
                params=params,
                headers=headers,
                timeout=10,
            )
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, response.status_code)
            if response.status_code != 429:
                return envelope.get("data") or {}
            delay = response.headers.get("Retry-After")
            time.sleep(float(delay) if delay else 2**attempt)
        raise InfraiError("RATE_LIMITED", {"message": "retry budget exhausted"}, 429)

    def get_flag_value(self, key: str, user_id: str) -> dict:
        return self.call("GET", f"/v1/flags/get_value/{key}", {"user_id": user_id})

    def get_user(self, user_id: str) -> dict:
        return self.call("GET", f"/v1/auth/user/get/{user_id}")


# The shared key and base URL are intentional: flags and auth use this client.
