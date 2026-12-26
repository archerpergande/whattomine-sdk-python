"""Quota and receipt metadata shared by all responses."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RateLimit(BaseModel):
    """Immutable snapshot of the monthly quota at response time.

    All counts are required nonnegative integers.
    A remaining count of zero means the quota has been exhausted.

    Attributes:
        limit: Monthly request allowance for this subscription.
        used: Requests consumed this month.
        remaining: Requests left this month.
    """

    model_config = ConfigDict(frozen=True, strict=True)
    limit: int = Field(ge=0)
    used: int = Field(ge=0)
    remaining: int = Field(ge=0)


class Response(BaseModel):
    """Metadata shared by all successful operations.

    Concrete responses define data with the payload type for their operation.

    Attributes:
        received_at: Time in UTC when the client received the response headers.
    """

    received_at: datetime


class RateLimitedResponse(Response):
    """Response carrying a complete monthly quota snapshot.

    Attributes:
        rate_limit: Monthly quota reported for this request.
    """

    rate_limit: RateLimit
