from django.urls import path
from . import views
from . import auth_utils

app_name = "alerts"

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", auth_utils.restaurant_login, name="login"),
    path("logout/", auth_utils.restaurant_logout, name="logout"),
    path("dashboard/", auth_utils.dashboard, name="dashboard"),
    path("unpaid-tables/", views.unpaid_tables, name="unpaid_tables"),
    path("unpaid-tables/<int:order_id>/mark-paid/", views.mark_order_paid, name="mark_order_paid"),
    path("resolve/<int:alert_id>/", views.resolve_alert, name="resolve_alert"),
    path("call-waiter/", views.call_waiter, name="call_waiter"),
]
