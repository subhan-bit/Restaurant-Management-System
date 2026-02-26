from django.urls import path

from . import views

app_name = 'alerts'
urlpatterns = [
    path("", views.index, name="index"),
    path("unpaid-tables/", views.unpaid_tables, name="unpaid_tables"),
]