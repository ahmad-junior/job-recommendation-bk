from dataclasses import dataclass


@dataclass
class TokenResponse:
    """
    A structured response object that holds the user's token data.
    """

    id: int
    name: str
    isEmployer: bool
    isJobSeeker: bool
    isAdmin: bool
    access: str
    refresh: str
