from django.contrib import admin
from .models import Order, OrderItem
from menu.models import MenuItem

class WaiterAddItemInline(admin.TabularInline):
    """Inline for waiters to add new items to orders"""
    model = OrderItem
    extra = 1  # Show 1 empty row for adding new items
    fields = ("menu_item", "quantity", "waiter_added", "customer_approved")
    
    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        
        # Only show available menu items in dropdown
        if obj:
            formset.form.base_fields['menu_item'].queryset = MenuItem.objects.filter(available=True)
        
        return formset
    
 
class ExistingOrderItemInline(admin.TabularInline):
    """Show existing order items (read-only)"""
    model = OrderItem
    extra = 0
    max_num = 0
    fields = ("menu_item", "quantity", "price", "status_display")
    readonly_fields = ("menu_item", "quantity", "price", "status_display")
    can_delete = False
    
    def status_display(self, obj):
        if obj.waiter_added:
            if obj.customer_approved is None:
                return "⏳ Pending approval"
            elif obj.customer_approved:
                return "✓ Accepted"
            else:
                return "✗ Declined"
        return "✓ Customer ordered"
    status_display.short_description = "Status"
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Show all items
        return qs
    


# class OrderItemInline(admin.TabularInline):
#     model = OrderItem
#     extra = 0
#     fields = ("menu_item", "quantity", "price")
#     readonly_fields = ("menu_item", "quantity", "price")
#     can_delete = False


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
    inlines = [ExistingOrderItemInline, WaiterAddItemInline]

    def get_inline_instances(self, request, obj=None):
        # Only show add items inline if order is not SERVED or CANCELLED
        if obj and (obj.status in ['SERVED', 'CANCELLED'] or obj.paid):
            # Only show existing items (read-only)
            return [inline(self.model, self.admin_site) for inline in [ExistingOrderItemInline]]
        return super().get_inline_instances(request, obj)
    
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
    
    def save_formset(self, request, form, formset, change):
        """Save the formset and ensure price is set for new items."""
        instances = formset.save(commit=False)

        # Safety net: block adding items to a paid order
        order = form.instance
        if order.paid:
            self.message_user(request, "Cannot add items to an already paid order.", level='error')
            return

        for instance in instances:
            # Auto-set price from menu item if not set
            if not instance.price and instance.menu_item:
                instance.price = instance.menu_item.price
            
            # Mark as waiter-added if this is a new item
            if not instance.pk:  # This is a new item
                instance.waiter_added = True
                instance.customer_approved = None  # Pending approval
            
            instance.save()
        
        # Save many-to-many relationships if any
        formset.save_m2m()
        
        # Delete marked instances
        for instance in formset.deleted_objects:
            instance.delete()


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "menu_item", "quantity", "price", "approval_status")
    list_filter = ("order", "waiter_added", "customer_approved")
    search_fields = ("menu_item__name", "order__name")
    fields = ("order", "menu_item", "quantity", "price", "waiter_added", "customer_approved")
    def approval_status(self, obj):
        if obj.waiter_added:
            if obj.customer_approved is None:
                return "Pending"
            elif obj.customer_approved:
                return "Accepted"
            else:
                return "Declined"
        return "Customer ordered"
    approval_status.short_description = "Status"
    
    def save_model(self, request, obj, form, change):
        # Auto-fill price if not set
        if not obj.price and obj.menu_item:
            obj.price = obj.menu_item.price
        super().save_model(request, obj, form, change)
 