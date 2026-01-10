def __get_list(value: str | None, *, default=None, separator=",") -> list[str]:
    """
    Converts a comma-separated environment variable into a list.

    Examples:
        "a,b,c"        -> ["a", "b", "c"]
        " a , b , c "  -> ["a", "b", "c"]
        "" or None     -> default or []
    """
    if not value:
        return default or []

    return [item.strip() for item in value.split(separator) if item.strip()]


def __get_bool(value: str | None, default=False) -> bool:
    """
    Docstring for __get_bool

    :param value: Description
    :type value: str | None
    :param default: Description
    :return: Description
    :rtype: bool
    """
    if value is None:
        return default
    return value.lower() in ("1", "true", "yes", "on")
