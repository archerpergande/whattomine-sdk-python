"""Retry policy shared by blocking and asynchronous HTTP requests."""

import random
import time
from email.utils import parsedate_to_datetime

import httpx2 as http


def _retry_after(header: str) -> float:
    """Parse Retry-After seconds or an HTTP date, falling back to zero on invalid input."""
    if header.isascii() and header.isdigit():
        return float(header)
    try:
        return parsedate_to_datetime(header).timestamp() - time.time()
    except (ValueError, TypeError, OverflowError, OSError):
        return 0


def retry_delay(
    method: str, attempt: int, limit: int, result: http.Response | http.HTTPError
) -> float | None:
    """Choose the delay before another attempt at a transient GET failure.

    Args:
        method: HTTP method for the current request.
        attempt: Zero-based index of the attempt that just finished.
        limit: Maximum number of retries after the initial request.
        result: HTTP response or transport exception from this attempt.

    Returns:
        Seconds to wait, including any applicable Retry-After minimum, or
        None to stop. A server delay above ten seconds ends retries.
    """
    if method != "GET" or attempt >= limit:
        return None
    wait = 0.0
    if isinstance(result, http.Response):
        # HTTP 429 signals a monthly quota, so a short delay will not replenish it.
        if result.status_code not in (502, 503, 504):
            return None
        wait = _retry_after(result.headers.get("Retry-After", "").strip())
        if wait > 10:
            return None
    elif not isinstance(result, (http.ConnectError, http.ConnectTimeout, http.ReadTimeout)):
        return None
    return max(wait, random.uniform(0, min(2, 0.25 * 2**attempt)))
