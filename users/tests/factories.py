import random
from datetime import timedelta

import factory
from django.utils import timezone
from factory import Faker, LazyFunction, Sequence

import constants.choices as custom_choices
import users.models as user_models


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = user_models.User
        skip_postgeneration_save = True

    username = Sequence(lambda n: f"user{n}")
    first_name = Faker("first_name")
    last_name = Faker("last_name")
    email = Sequence(lambda n: f"user{n}@example.com")
    contact_number = Faker("bothify", text="+92##########")
    gender = LazyFunction(lambda: random.choice([c[0] for c in custom_choices.GENDER_CHOICES]))
    is_verified = Faker("boolean")
    status = LazyFunction(lambda: random.choice([c[0] for c in custom_choices.USER_STATUS_CHOICES]))
    is_admin = Faker("boolean")
    last_login_time = LazyFunction(timezone.now)
    login_attempts = Faker("random_int", min=0, max=5)
    lockout_until = LazyFunction(lambda: timezone.now() + timedelta(days=random.randint(0, 5)))
    is_job_seeker = Faker("boolean")
    is_employer = Faker("boolean")
    about = Faker("paragraph", nb_sentences=3)
    current_job_title = Faker("job")
    country = Faker("country")
    city = Faker("city")
    current_salary = Faker("pydecimal", left_digits=5, right_digits=2, positive=True)
    expected_salary = Faker("pydecimal", left_digits=5, right_digits=2, positive=True)
    password = factory.PostGenerationMethodCall("set_password", "Valid@1234")
