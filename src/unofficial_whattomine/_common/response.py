"""Quota and receipt metadata shared by all responses."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RateLimit(BaseModel):
    """Immutable snapshot of the monthly quota at response time.

    Missing or malformed headers produce None for the affected counts.
    A remaining count of zero means the quota has been exhausted.

    Attributes:
        limit: Monthly request allowance for this subscription.
        used: Requests consumed this month.
        remaining: Requests left this month.
    """

    model_config = ConfigDict(frozen=True)
    limit: int | None
    used: int | None
    remaining: int | None


class Response(BaseModel):
    """Metadata shared by all successful operations.

    Each subclass defines data with the payload type for that operation.

    Attributes:
        received_at: Time in UTC when the client received the response headers.
        rate_limit: Monthly quota reported for this request.
    """

    received_at: datetime
    rate_limit: RateLimit
