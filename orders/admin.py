from django.contrib import admin
from .models import Order

# Register your models here.

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "is_delayed", "menu_item", "name", "table", "status", "created_at", "time_since_placed")
    list_filter = ("status", "table")
    readonly_fields = ("created_at", "preparing_at", "ready_at", "served_at", 
                       "time_since_placed", "time_in_preparing", 
                       "time_waiting_for_delivery", "total_time")
    search_fields = ("name", "table", "menu_item")
    date_hierarchy = ("created_at")
    list_editable = ("status",)
    
    def get_queryset(self, request):
        """Filter orders based on user permissions"""
        qs = super().get_queryset(request)
        
        # Kitchen staff should only see orders that are PLACED, PREPARING, or READY
        if request.user.groups.filter(name='Kitchen').exists():
            qs = qs.exclude(status__in=['SERVED', 'REQUESTED'])
        
        return qs
    
    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == "status":
            # Check if user is in the kitchen group
            if request.user.groups.filter(name='Kitchen').exists():
                # Only allow PLACED, PREPARING, and READY statuses for kitchen staff
                kwargs['choices'] = [
                    choice for choice in Order.STATUS_CHOICES 
                    if choice[0] in ['PLACED', 'PREPARING', 'READY', 'CANCELLED']
                ]
        return super().formfield_for_choice_field(db_field, request, **kwargs)