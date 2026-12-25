"""
DomSect Extract API — Python SDK prototype (v0.1.0).

Single dependency: ``requests``.  Key is read from the ``DOMSECT_API_KEY``
environment variable unless passed explicitly.  Never hardcode keys.

Basic use::

    from domsect import DomSectClient

    client = DomSectClient()  # reads DOMSECT_API_KEY
    result = client.extract(
        "https://www.ebay.com/itm/267768858579",
        schema={"title": "string", "price": "string"},
        engine="iris",
    )
    print(result.data)            # {"title": ..., "price": ...}
    print(client.credits_used)    # running tally, this process only

Billing reminder: only HTTP 200 with schema-valid JSON is billed
(iris=1, athena=2, navajo=3 credits/page).  404/422/5xx cost 0 credits.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

import requests

__version__ = "0.1.0"

BASE_URL = "https://api.domsect.io"
ENGINE_CREDITS = {"iris": 1, "athena": 2, "navajo": 3}


# ---------------------------------------------------------------- errors

class DomSectError(Exception):
    """Base class for all SDK errors."""


class AuthenticationError(DomSectError):
    """Missing key (401) or no key configured."""


class BadRequestError(DomSectError):
    """HTTP 400 — missing url or malformed schema. Fix the caller."""


class PageUnfetchableError(DomSectError):
    """HTTP 404 — page not found or unfetchable. Costs 0 credits."""


class ExtractionFailedError(DomSectError):
    """HTTP 422 — extraction failed to produce schema-valid output.

    Costs 0 credits. Typical fixes: simplify the schema, or step the
    engine up (iris -> athena).
    """


class ServerError(DomSectError):
    """HTTP 5xx — gateway or model failure. Costs 0 credits."""


class RateLimitError(DomSectError):
    """Raised only after the client's 429 retries are exhausted."""

    def __init__(self, message: str, retry_after: Optional[int] = None):
        super().__init__(message)
        self.retry_after = retry_after


_STATUS_TO_ERROR = {
    400: BadRequestError,
    401: AuthenticationError,
    404: PageUnfetchableError,
    422: ExtractionFailedError,
}


# ---------------------------------------------------------------- result

@dataclass
class ExtractionResult:
    """One successful extraction."""

    data: Dict[str, Any]
    latency_ms: int
    credits: int
    engine: str
    raw: Dict[str, Any] = field(repr=False)


# ---------------------------------------------------------------- client

class DomSectClient:
    """Thin typed client over POST /v1/extract."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = BASE_URL,
        timeout: int = 60,
        max_429_retries: int = 4,
    ):
        key = api_key or os.environ.get("DOMSECT_API_KEY")
        if not key:
            raise AuthenticationError(
                "No API key. Pass api_key= or set DOMSECT_API_KEY. "
                "Get a key at https://domsect.io (free trial, no card)."
            )
        self._key = key
        self._base = base_url.rstrip("/")
        self._timeout = timeout
        self._max_429_retries = max_429_retries
        self._session = requests.Session()
        self._closed = False
        self._session.headers.update({"Authorization": f"Bearer {key}"})
        self.credits_used = 0  # running tally for this client instance

    def close(self) -> None:
        """Release the HTTP session. Repeated calls are safe."""
        if not self._closed:
            self._session.close()
            self._closed = True

    def _ensure_open(self) -> None:
        if self._closed:
            raise DomSectError("DomSectClient is closed")

    def __enter__(self) -> DomSectClient:
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()

    def extract(
        self,
        url: str,
        schema: Optional[Dict[str, str]] = None,
        engine: str = "iris",
        stealth: bool = False,
        timeout: Optional[int] = None,
    ) -> ExtractionResult:
        """Extract structured data from a public web page.

        Args:
            url: Target page URL (public, no login/paywall).
            schema: {"field": "type"} — returned ``data`` matches this shape
                on successful runs.
            engine: "iris" (1 credit), "athena" (2), "navajo" (3, US-soil).
            stealth: Reserved; keep False for now.
        """
        self._ensure_open()
        if engine not in ENGINE_CREDITS:
            raise BadRequestError(f"engine must be one of {sorted(ENGINE_CREDITS)}")

        payload: Dict[str, Any] = {
            "url": url,
            "schema_definition": schema or {},
            "engine": engine,
            "stealth": stealth,
        }

        resp = self._post_with_retry(payload, timeout or self._timeout)

        if resp.status_code == 200:
            body = resp.json()
            result = ExtractionResult(
                data=body["data"],
                latency_ms=body.get("latency_ms", 0),
                credits=body.get("usage", {}).get("credits", 0),
                engine=engine,
                raw=body,
            )
            self.credits_used += result.credits
            return result

        if resp.status_code == 429:
            raise RateLimitError(
                f"Rate limited after {self._max_429_retries} retries.",
                retry_after=self._last_retry_after,
            )
        if resp.status_code >= 500:
            raise ServerError(f"HTTP {resp.status_code} (0 credits): {resp.text[:200]}")

        err_cls = _STATUS_TO_ERROR.get(resp.status_code, DomSectError)
        raise err_cls(f"HTTP {resp.status_code}: {resp.text[:200]}")

    # -- internals ----------------------------------------------------

    def _post_with_retry(self, payload: Dict[str, Any], timeout: int) -> requests.Response:
        self._last_retry_after = None
        for attempt in range(self._max_429_retries + 1):
            resp = self._session.post(
                f"{self._base}/v1/extract", json=payload, timeout=timeout
            )
            if resp.status_code != 429 or attempt == self._max_429_retries:
                return resp
            wait = int(resp.headers.get("Retry-After", 2 ** attempt))
            self._last_retry_after = wait
            time.sleep(wait)
        raise AssertionError("unreachable")  # pragma: no cover


__all__ = [
    "DomSectClient",
    "ExtractionResult",
    "DomSectError",
    "AuthenticationError",
    "BadRequestError",
    "PageUnfetchableError",
    "ExtractionFailedError",
    "RateLimitError",
    "ServerError",
    "ENGINE_CREDITS",
    "__version__",
]
