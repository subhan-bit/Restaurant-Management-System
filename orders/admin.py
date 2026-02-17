from django.contrib import admin
from .models import Order, OrderItem

# Register your models here.

class OrderItemInline(admin.TabularInline):
    """Inline display of order items within the Order admin"""
    model = OrderItem
    extra = 0
    fields = ("menu_item", "quantity", "price")
    readonly_fields = ("menu_item", "quantity", "price")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "is_delayed", "name", "table", "status", "created_at", "time_since_placed")
    list_filter = ("status", "table")
    readonly_fields = ("created_at", "preparing_at", "ready_at", "served_at", 
                       "time_since_placed", "time_in_preparing", 
                       "time_waiting_for_delivery", "total_time")
    search_fields = ("name", "table")
    date_hierarchy = ("created_at")
    list_editable = ("status",)
    inlines = [OrderItemInline]
    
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


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "menu_item", "quantity", "price")
    list_filter = ("order",)
    search_fields = ("menu_item__name", "order__name")
    readonly_fields = ("order", "menu_item", "price")