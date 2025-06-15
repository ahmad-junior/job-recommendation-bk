import pytest

import JRS.cache_config as cache_config


@pytest.mark.django_db
class TestSalexCacheConfig:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.redis_user = "testuser"

    def test_redis_config_with_user(self, monkeypatch):
        monkeypatch.setenv("REDIS_PASSWORD", "secret")
        monkeypatch.setenv("REDIS_HOST", "localhost")
        monkeypatch.setenv("REDIS_PORT", "6379")
        monkeypatch.setenv("REDIS_DB", "1")

        config = cache_config.CacheConfig(redis_user=self.redis_user)
        cache = config.get_cache_config()

        assert cache["default"]["BACKEND"] == "django_redis.cache.RedisCache"
        assert "testuser:secret" in cache["default"]["LOCATION"]
        assert cache["default"]["OPTIONS"]["CLIENT_CLASS"] == "django_redis.client.DefaultClient"

    def test_redis_config_without_user(self, monkeypatch):
        monkeypatch.setenv("REDIS_PASSWORD", "secret")
        monkeypatch.setenv("REDIS_HOST", "redis_host")
        monkeypatch.setenv("REDIS_PORT", "6380")
        monkeypatch.setenv("REDIS_DB", "2")

        config = cache_config.CacheConfig()
        cache = config.get_cache_config()

        assert cache["default"]["BACKEND"] == "django_redis.cache.RedisCache"
        assert "redis://:secret@redis_host:6380/2" in cache["default"]["LOCATION"]

    def test_in_memory_cache_config(self, monkeypatch):
        monkeypatch.setenv("USE_IN_MEMORY_CACHE", "True")

        config = cache_config.CacheConfig()
        cache = config.get_cache_config()

        assert cache["default"]["BACKEND"] == "django.core.cache.backends.locmem.LocMemCache"
        assert cache["default"]["LOCATION"] == "default"

    def test_default_env_values_used(self, monkeypatch):
        monkeypatch.delenv("REDIS_PASSWORD", raising=False)
        monkeypatch.delenv("REDIS_HOST", raising=False)
        monkeypatch.delenv("REDIS_PORT", raising=False)
        monkeypatch.delenv("REDIS_DB", raising=False)
        monkeypatch.delenv("USE_IN_MEMORY_CACHE", raising=False)

        config = cache_config.CacheConfig(redis_user=self.redis_user)
        cache = config.get_cache_config()

        assert "localhost" in cache["default"]["LOCATION"]
        assert ":6379" in cache["default"]["LOCATION"]
        assert "/0" in cache["default"]["LOCATION"]
