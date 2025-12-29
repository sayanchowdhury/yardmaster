"""HTTP helpers"""

from __future__ import annotations

from typing import Any, Dict, Optional

import requests


class HttpClient:
    def __init__(self, timeout: int = 30, retries: int = 3, verify_ssl: bool = True) -> None:
        self.timeout = timeout
        self.retries = retries
        self.verify_ssl = verify_ssl
        self.session = requests.Session()

    def get_json(self, url: str, headers: Optional[Dict[str, str]] = None) -> Any:
        last_exc: Optional[Exception] = None
        for _ in range(max(1, self.retries)):
            try:
                resp = self.session.get(url, headers=headers, timeout=self.timeout, verify=self.verify_ssl)
                resp.raise_for_status()
                return resp.json()
            except Exception as e:  # noqa: BLE001
                last_exc = e
        raise RuntimeError(f"GET failed for {url}") from last_exc
