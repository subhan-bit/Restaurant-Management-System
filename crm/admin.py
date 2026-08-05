from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'loyalty_points', 'order_count', 'total_spent')
    search_fields = ('name', 'email', 'phone')