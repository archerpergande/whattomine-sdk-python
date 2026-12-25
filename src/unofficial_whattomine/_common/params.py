"""Validation and query encoding shared across resource domains."""

from datetime import date

from ..exceptions import InvalidRequestError


def validate_id(value: int) -> int:
    """Validate an integer ID before inserting it into a path.

    Args:
        value: Identifier supplied to the resource method.

    Returns:
        The original integer.

    Raises:
        InvalidRequestError: The value is a boolean or another non-integer type.
    """
    if type(value) is not int:
        raise InvalidRequestError("Expected an integer ID")
    return value


def history_params(coin_tag: str | None) -> dict[str, str]:
    """Build the optional hardware history filter.

    Args:
        coin_tag: Coin ticker, or None for the highest daily revenue.

    Returns:
        Query parameters with the filter omitted when no ticker is supplied.

    Raises:
        InvalidRequestError: A supplied ticker is not a string.
    """
    if coin_tag is not None and not isinstance(coin_tag, str):
        raise InvalidRequestError("coin_tag must be a string")
    return {} if coin_tag is None else {"coin_tag": coin_tag}


def date_params(start: date | None, end: date | None) -> dict[str, str]:
    """Encode independent statistics history bounds.

    Args:
        start: First requested day, or None for the service default.
        end: Last requested day, or None for the service default.

    Returns:
        ISO date strings for the supplied bounds only.

    Raises:
        InvalidRequestError: A bound is a datetime or another non-date value.
    """
    params = {}
    for name, value in (("start_date", start), ("end_date", end)):
        if value is not None:
            if type(value) is not date:
                raise InvalidRequestError(f"{name} must be a datetime.date")
            params[name] = value.isoformat()
    return params
