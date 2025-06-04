import re

import pytest

import constants.regex as common_regex


@pytest.mark.django_db
class TestConstantRegex:

    @pytest.fixture(autouse=True)
    def setup(self):

        self.valid_password = "Password123!"
        self.invalid_password = "12345"

    def test_regex_validations(self):

        assert re.match(common_regex.PASSWORD_REGEX, self.valid_password)

        assert not re.match(common_regex.PASSWORD_REGEX, self.invalid_password)
        assert not re.match(common_regex.PASSWORD_REGEX, self.invalid_password)
