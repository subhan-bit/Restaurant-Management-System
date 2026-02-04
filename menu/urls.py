from django.urls import path

from . import views

app_name = 'menu'
urlpatterns = [
    path("", views.index, name="index"),
    path("list/", views.menu_list, name="menu_list"),
    path("full/", views.menu_full, name="menu_full"),
]
