from contextlib import ExitStack
from unittest.mock import patch

import pytest
from django.forms.models import model_to_dict

import common.exceptions as custom_exceptions
import constants.response_messages as messages
import users.api.serializers as user_serializers
import users.tests.factories as user_factories


@pytest.mark.django_db
class TestUserSerializers:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.valid_user_data = user_factories.UserFactory.build(
            email="testvalidserializer@serializer.com", is_verified=True
        )
        self.valid_user_data = model_to_dict(self.valid_user_data)

    def test_register_serializer_success(self):
        with ExitStack() as stack:
            stack.enter_context(
                patch("users.api.persistence.UserPersistence.check_user_exists", return_value=False)
            )
            mock_create = stack.enter_context(
                patch("users.api.persistence.UserPersistence.create_user")
            )

            serializer = user_serializers.RegisterSerializer(data=self.valid_user_data)
            assert serializer.is_valid(), serializer.errors

            result = serializer.save()
            mock_create.assert_called_once()
            assert result is not None

    def test_register_serializer_error(self):
        with patch("users.api.persistence.UserPersistence.check_user_exists", return_value=True):
            serializer = user_serializers.RegisterSerializer(data=self.valid_user_data)

            with pytest.raises(custom_exceptions.UserFoundException) as exc:
                serializer.is_valid(raise_exception=True)

            assert str(exc.value.detail) == messages.USER_EXISTS_MESSAGE
