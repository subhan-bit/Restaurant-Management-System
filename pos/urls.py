from django.urls import path
from . import views

app_name = 'pos'
urlpatterns = [
    path('', views.pos_terminal, name='terminal'),
    path('receipt/<int:order_id>/', views.receipt, name='receipt'),
]