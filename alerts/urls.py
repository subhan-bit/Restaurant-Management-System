from django.urls import path

from . import views

app_name = 'alerts'
urlpatterns = [
    path("", views.index, name="index"),
    path("help/<int:order_id>/", views.create_help_request, name="create_help_request"),
]