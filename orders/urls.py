from django.urls import path

from . import views

app_name = 'orders'
urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('success/<int:order_id>/', views.order_success, name='order_success'),
    path('track/<int:order_id>/', views.track_order, name='track_order'),
]