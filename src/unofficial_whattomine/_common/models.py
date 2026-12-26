"""Validation policies for request and result models."""

from pydantic import BaseModel, ConfigDict


class RequestModel(BaseModel):
    """Base for strict request inputs.

    Unknown fields, non-finite numbers and invalid assignments are rejected.
    Nested inputs are revalidated before the calculation request is sent.
    """

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
        strict=True,
        validate_assignment=True,
        revalidate_instances="always",
    )


class ResultModel(BaseModel):
    """Base for service data that preserves new fields in model_extra."""

    model_config = ConfigDict(extra="allow", allow_inf_nan=False)
