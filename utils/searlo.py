"""Shared helpers for the Searlo tools: one HTTP call and result trimming."""

from __future__ import annotations

from typing import Any

import httpx

BASE_URL = "https://api.searlo.tech/api/v1"
USER_AGENT = "dify-plugin-searlo"


class SearloAPIError(Exception):
    """An error answer from the Searlo API, or a network failure."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        code: str | None = None,
        retryable: bool = False,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.retryable = retryable


def searlo_get(api_key: str, path: str, params: dict[str, Any], timeout: float = 60.0) -> dict[str, Any]:
    """GET a Searlo endpoint and return the JSON body, or raise SearloAPIError."""
    if not api_key:
        raise SearloAPIError("No Searlo API key is set for this plugin.")
    query = {k: v for k, v in params.items() if v is not None and v != ""}
    try:
        response = httpx.get(
            BASE_URL + path,
            params=query,
            headers={
                "x-api-key": api_key,
                "Accept": "application/json",
                "User-Agent": USER_AGENT,
            },
            timeout=timeout,
        )
    except httpx.HTTPError as exc:
        raise SearloAPIError(f"Network error calling the Searlo API: {exc}", retryable=True) from exc

    try:
        body = response.json()
    except ValueError:
        body = {"message": response.text[:500]}
    if not isinstance(body, dict):
        body = {"data": body}

    if response.status_code < 400 and body.get("success") is not False:
        return body

    status = response.status_code
    message = str(body.get("message") or body.get("error") or f"HTTP {status}")
    if status == 401:
        message = "Invalid or missing Searlo API key."
    elif status == 402:
        message = f"Not enough Searlo credits: {message}"
    raise SearloAPIError(
        f"Searlo API error {status}: {message}",
        status_code=status,
        code=body.get("code") or body.get("errorCode"),
        retryable=status == 429 or bool(body.get("retryable")),
    )


def pick(item: dict[str, Any], fields: tuple[str, ...]) -> dict[str, Any]:
    """Keep the listed fields that have a value."""
    return {f: item[f] for f in fields if item.get(f) not in (None, "", [])}


def result_list(body: dict[str, Any], key: str, fields: tuple[str, ...]) -> list[dict[str, Any]]:
    """The trimmed list of results under `key` in an API response."""
    items = body.get(key) or []
    return [pick(i, fields) for i in items if isinstance(i, dict)]


def as_int(value: Any, default: int, low: int, high: int) -> int:
    """Read an integer tool parameter, clamped to the API's range."""
    try:
        number = int(float(value))
    except (TypeError, ValueError):
        number = default
    return max(low, min(number, high))


def text_param(value: Any) -> str | None:
    """Read an optional text parameter: stripped, or None when empty."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None
