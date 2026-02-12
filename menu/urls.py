from django.urls import path

from . import views

app_name = 'menu'
urlpatterns = [
    path("", views.index, name="index"),
    path("list/", views.menu_list, name="menu_list"),
    path("full/", views.menu_full, name="menu_full"),

    path('basket/add/<int:item_id>/', views.add_to_basket, name='add_to_basket'),
    path('basket/update/', views.update_basket, name='update_basket'),
    path('basket/remove/', views.remove_from_basket, name='remove_from_basket'),
]
