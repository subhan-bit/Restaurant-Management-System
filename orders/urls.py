from django.urls import path

from . import views

app_name = 'orders'
urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('success/<int:order_id>/', views.order_success, name='order_success'),
    path('track/', views.track_order, name='track_order'),
    path('manager/', views.manager_dashboard, name='manager_dashboard'),
    path('mark-paid/<int:order_id>/', views.mark_order_paid, name='mark_order_paid'),
    path('pay/<int:order_id>/', views.stripe_payment_page, name='stripe_payment_page'),
    path('payment-complete/<int:order_id>/', views.payment_complete, name='payment_complete'),

]