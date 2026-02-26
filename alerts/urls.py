from django.urls import path

from . import views

app_name = 'alerts'
urlpatterns = [
    path("", views.index, name="index"),
    path('call-waiter/', views.call_waiter, name='call_waiter'),
]