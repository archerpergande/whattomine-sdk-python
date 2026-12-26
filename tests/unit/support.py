"""HTTP responses and failures queued by individual tests."""

from dataclasses import dataclass, field

import httpx2


def quota_headers(used: int = 1) -> dict[str, str]:
    """Return fresh headers for a successful mock response."""
    return {
        "X-RateLimit-Limit": "100",
        "X-RateLimit-Used": str(used),
        "X-RateLimit-Remaining": str(100 - used),
    }


@dataclass
class MockAPI:
    outcomes: list[httpx2.Response | httpx2.HTTPError] = field(default_factory=list)
    requests: list[httpx2.Request] = field(default_factory=list)

    def __call__(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(request)
        assert self.outcomes, f"Unexpected request: {request.method} {request.url.path}"
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, httpx2.HTTPError):
            raise outcome
        return outcome

    def respond(self, data: object) -> None:
        self.outcomes.append(httpx2.Response(200, json=data, headers=quota_headers()))

    def single_request(self, path: str, method: str = "GET") -> httpx2.Request:
        (request,) = self.requests
        assert request.method == method
        assert request.url.path == "/api/v1/" + path
        return request
