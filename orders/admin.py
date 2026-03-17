from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ("menu_item", "quantity", "price")
    readonly_fields = ("menu_item", "quantity", "price")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "is_delayed",
        "name",
        "service_type",   # ✅ NEW
        "table",
        "status",
        "created_at",
        "time_since_placed"
    )

    list_filter = ("status", "service_type", "table")  # ✅ UPDATED

    readonly_fields = (
        "created_at", "preparing_at", "ready_at", "served_at",
        "time_since_placed", "time_in_preparing",
        "time_waiting_for_delivery", "total_time"
    )

    search_fields = ("name", "table")
    date_hierarchy = "created_at"
    list_editable = ("status",)
    inlines = [OrderItemInline]
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.groups.filter(name='Kitchen').exists():
            qs = qs.exclude(status__in=['SERVED', 'REQUESTED'])
        return qs
    
    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == "status":
            if request.user.groups.filter(name='Kitchen').exists():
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