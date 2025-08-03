import django_filters

import logs.models as log_models


class RequestLogFilter(django_filters.FilterSet):
    start_date = django_filters.DateFilter(field_name="created_at", lookup_expr="gte")
    end_date = django_filters.DateFilter(field_name="created_at", lookup_expr="lte")
    user = django_filters.NumberFilter(field_name="user_id")
    method = django_filters.CharFilter(field_name="method", lookup_expr="exact")
    path = django_filters.CharFilter(field_name="path", lookup_expr="icontains")
    response_status_code = django_filters.NumberFilter(field_name="response_status_code")

    class Meta:
        model = log_models.RequestLog
        fields = [
            "user",
            "start_date",
            "end_date",
            "method",
            "path",
            "response_status_code",
        ]
