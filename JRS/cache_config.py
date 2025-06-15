import os


class CacheConfig:
    """
    Class to handle cache configuration, including Redis and in-memory cache.
    """

    def __init__(self, redis_user: str | None = None):
        self.redis_user = redis_user

    def __get_redis_url(self) -> str:
        """
        Generate the Redis URL based on the environment variables.

        Returns:
            str: The Redis connection URL.
        """
        if self.redis_user:
            redis_url = (
                f"redis://{self.redis_user}:{os.environ.get('REDIS_PASSWORD', '')}"
                f"@{os.environ.get('REDIS_HOST', 'localhost')}:{os.environ.get('REDIS_PORT', '6379')}"
                f"/{os.environ.get('REDIS_DB', '0')}"
            )
        else:
            redis_url = (
                f"redis://:{os.environ.get('REDIS_PASSWORD', '')}"
                f"@{os.environ.get('REDIS_HOST', 'localhost')}:{os.environ.get('REDIS_PORT', '6379')}"
                f"/{os.environ.get('REDIS_DB', '0')}"
            )
        return redis_url

    def get_cache_config(self) -> dict:
        """
        Determine the cache configuration based on whether to use in-memory cache
        or Redis cache, depending on the environment variable.

        Returns:
            dict: The cache configuration dictionary for Django.
        """
        use_in_memory_cache = os.environ.get("USE_IN_MEMORY_CACHE", "False") == "True"

        if use_in_memory_cache:
            return {
                "default": {
                    "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                    "LOCATION": "default",
                }
            }
        else:
            redis_url = self.__get_redis_url()
            return {
                "default": {
                    "BACKEND": "django_redis.cache.RedisCache",
                    "LOCATION": redis_url,
                    "OPTIONS": {
                        "CLIENT_CLASS": "django_redis.client.DefaultClient",
                    },
                }
            }
