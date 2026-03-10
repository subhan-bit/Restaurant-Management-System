from django.urls import path
from . import views

app_name = 'alerts'

urlpatterns = [
    path("", views.index, name="index"),
    path("unpaid-tables/", views.unpaid_tables, name="unpaid_tables"),
    path("help/<int:order_id>/", views.create_help_request, name="create_help_request"),
    path("resolve/<int:alert_id>/", views.resolve_alert, name="resolve_alert"),
    path("call-waiter/", views.call_waiter, name="call_waiter"),
]
