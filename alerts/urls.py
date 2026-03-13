from django.urls import path
from . import views

app_name = "alerts"

urlpatterns = [
    path("", views.index, name="index"),
    path("unpaid-tables/", views.unpaid_tables, name="unpaid_tables"),
    path("resolve/<int:alert_id>/", views.resolve_alert, name="resolve_alert"),
    path("call-waiter/", views.call_waiter, name="call_waiter"),
]
