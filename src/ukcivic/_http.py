"""Small JSON-over-HTTP layer built on the standard library.

Keeping this dependency-free means ukcivic installs cleanly anywhere,
including locked-down council and newsroom environments.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, Optional, Tuple

from . import __version__
from .errors import APIError, NotFound, RateLimited

USER_AGENT = f"ukcivic/{__version__} (+https://github.com/pirateboy69/ukcivic)"

# A transport takes (method, url, body) and returns (status, parsed_json).
# Tests swap this out so nothing touches the network.
Transport = Callable[[str, str, Optional[bytes]], Tuple[int, Any]]

RETRY_STATUSES = {429, 500, 502, 503, 504}


def urllib_transport(timeout: float = 10.0) -> Transport:
    def _send(method: str, url: str, body: Optional[bytes]) -> Tuple[int, Any]:
        headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                return resp.status, json.loads(raw) if raw else None
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            try:
                payload = json.loads(raw) if raw else None
            except ValueError:
                payload = None
            return exc.code, payload

    return _send


class HTTPClient:
    """JSON client with retries, backoff and a small in-memory TTL cache."""

    def __init__(
        self,
        transport: Optional[Transport] = None,
        retries: int = 2,
        backoff: float = 0.5,
        cache_ttl: float = 300.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._transport = transport or urllib_transport()
        self._retries = retries
        self._backoff = backoff
        self._cache_ttl = cache_ttl
        self._cache: Dict[str, Tuple[float, Any]] = {}
        self._sleep = sleep

    def get(self, base: str, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        url = build_url(base, path, params)
        cached = self._cache.get(url)
        if cached and cached[0] > time.monotonic():
            return cached[1]
        data = self._request("GET", url, None)
        if self._cache_ttl > 0:
            self._cache[url] = (time.monotonic() + self._cache_ttl, data)
        return data

    def post(self, base: str, path: str, payload: Any) -> Any:
        url = build_url(base, path, None)
        return self._request("POST", url, json.dumps(payload).encode("utf-8"))

    def _request(self, method: str, url: str, body: Optional[bytes]) -> Any:
        attempt = 0
        while True:
            try:
                status, data = self._transport(method, url, body)
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                if attempt >= self._retries:
                    raise APIError(f"Network error calling {redact(url)}: {exc}") from exc
                status, data = None, None
            if status is not None and 200 <= status < 300:
                return data
            if status == 404:
                raise NotFound(_message(data) or f"Not found: {redact(url)}", status=404, payload=data)
            if status == 403 and "whatdotheyknow.com" in url:
                raise APIError(
                    "WhatDoTheyKnow refused the request (HTTP 403). It blocks some cloud and "
                    "data-centre IPs; try from another network.",
                    status=403,
                    payload=data,
                )
            if status is not None and status not in RETRY_STATUSES:
                raise APIError(
                    _message(data) or f"HTTP {status} from {redact(url)}", status=status, payload=data
                )
            if attempt >= self._retries:
                if status == 429:
                    raise RateLimited(f"Rate limited by {redact(url)}", status=429, payload=data)
                raise APIError(f"HTTP {status} from {redact(url)} after retries", status=status, payload=data)
            self._sleep(self._backoff * (2**attempt))
            attempt += 1


def build_url(base: str, path: str, params: Optional[Dict[str, Any]]) -> str:
    url = base.rstrip("/") + "/" + path.lstrip("/")
    if params:
        clean = {k: v for k, v in params.items() if v is not None}
        if clean:
            url += ("&" if "?" in url else "?") + urllib.parse.urlencode(clean)
    return url


def redact(url: str) -> str:
    """Strip API keys from URLs before they reach error messages or logs."""
    parts = urllib.parse.urlsplit(url)
    if not parts.query:
        return url
    query = [
        (k, "***" if k.lower() in {"auth_token", "key", "api_key", "token"} else v)
        for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    ]
    return urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))


def _message(data: Any) -> Optional[str]:
    if isinstance(data, dict):
        for key in ("error", "message", "detail"):
            if isinstance(data.get(key), str):
                return data[key]
    return None
