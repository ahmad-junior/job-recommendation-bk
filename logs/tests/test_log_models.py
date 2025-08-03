import pytest

from logs.tests import factories as log_factories


@pytest.mark.django_db
class TestLogModels:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.dump_log = log_factories.RequestLogFactory.build()

    def test_log_valid_str_method(self):
        expected_str = (
            f"{self.dump_log.method} {self.dump_log.path} - {self.dump_log.response_status_code}"
        )
        assert str(self.dump_log) == expected_str
