from dataclasses import dataclass


@dataclass
class TokenResponse:
    """
    A structured response object that holds the user's token data.
    """

    id: int
    name: str
    access: str
    refresh: str
