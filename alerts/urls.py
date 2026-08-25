from django.urls import path

from .views import (
    alert_list,
    alert_detail,
    resolve_alert,
)


urlpatterns = [

    path(
        "",
        alert_list,
        name="alerts"
    ),

    path(
        "<int:alert_id>/",
        alert_detail,
        name="alert_detail"
    ),

    path(
        "<int:alert_id>/resolve/",
        resolve_alert,
        name="resolve_alert"
    ),

]