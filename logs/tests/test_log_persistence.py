import pytest
from django.forms.models import model_to_dict

import logs.api.persistence as log_persistence
from logs.tests import factories as log_factories


@pytest.mark.django_db
class TestLogPersistence:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.valid_log = log_factories.RequestLogFactory.build()
        self.valid_log_data = model_to_dict(self.valid_log)

    def test_create_log_success(self):
        persisted_log = log_persistence.LogPersistence.create_log(self.valid_log_data)

        assert persisted_log is not None
        assert persisted_log.method == self.valid_log.method
        assert persisted_log.response_status_code == self.valid_log.response_status_code

    def test_create_log_fail(self):
        result = log_persistence.LogPersistence.create_log({})
        assert result is None
