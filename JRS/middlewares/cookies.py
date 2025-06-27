import os


class JWTAuthCookieMiddleware:
    """
    Middleware to inject JWT tokens from cookies into request headers.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        access_token = request.COOKIES.get(
            os.environ.get("ACCESS_TOKEN_COOKIE_NAME", "access_token")
        )
        refresh_token = request.COOKIES.get(
            os.environ.get("REFRESH_TOKEN_COOKIE_NAME", "refresh_token")
        )

        if access_token and "HTTP_AUTHORIZATION" not in request.META:
            request.META["HTTP_AUTHORIZATION"] = f"Bearer {access_token}"

        if refresh_token and "HTTP_REFRESH_TOKEN" not in request.META:
            request.META["HTTP_REFRESH_TOKEN"] = refresh_token

        return self.get_response(request)
