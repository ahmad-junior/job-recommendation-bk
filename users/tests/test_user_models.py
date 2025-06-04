import pytest

from users.tests import factories as user_factories


@pytest.mark.django_db
class TestUserModels:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.user = user_factories.UserFactory.create()

    def test_user_valid_str_method(self):
        expected_str = f"{self.user.first_name} {self.user.last_name} | ({self.user.email})"
        assert str(self.user) == expected_str

    def test_user_name_property(self):
        expected_str = f"{self.user.first_name} {self.user.last_name}"
        assert self.user.name == expected_str
