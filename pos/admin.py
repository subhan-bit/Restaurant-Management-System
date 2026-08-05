from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'method', 'amount_tendered', 'change_given', 'taken_by', 'created_at')
    list_filter = ('method',)