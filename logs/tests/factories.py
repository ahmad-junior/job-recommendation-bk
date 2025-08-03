import random

import factory
from django.utils import timezone
from factory import Faker, LazyFunction, SubFactory

import constants.helpers as const_helpers
import logs.models as log_models
import users.tests.factories as user_factory


class RequestLogFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = log_models.RequestLog
        skip_postgeneration_save = False

    user = SubFactory(user_factory.UserFactory)
    ip_address = Faker("ipv4")
    method = LazyFunction(lambda: random.choice(const_helpers.CONST_WARN_REQUEST_METHODS))
    path = factory.LazyFunction(lambda: "/api/resource/")
    endpoint = factory.LazyFunction(lambda: "/api/resource/")
    query_params = factory.LazyFunction(lambda: {"search": "test", "page": "1"})
    request_body = factory.LazyFunction(lambda: {"key": "value"})
    response_status_code = factory.LazyFunction(
        lambda: random.choice([200, 201, 400, 401, 403, 404, 500])
    )
    response_body = factory.LazyFunction(lambda: {"result": "ok"})
    user_agent = Faker("user_agent")
    referrer = Faker("uri")
    is_authenticated = factory.Faker("boolean")
    timestamp = factory.LazyFunction(timezone.now)
    duration_ms = factory.Faker("random_int", min=1, max=999)
