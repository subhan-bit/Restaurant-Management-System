from django.contrib import admin
from .models import Order

# Register your models here.

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("menu_item", "name", "table", "status", "created_at")
    list_filter = ("status", "table")
    
    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == "status":
            # Check if user is in the kitchen group
            if request.user.groups.filter(name='Kitchen').exists():
                # Exclude 'SERVED' status for kitchen staff
                kwargs['choices'] = [
                    choice for choice in Order.STATUS_CHOICES 
                    if choice[0] != 'SERVED'
                ]
        return super().formfield_for_choice_field(db_field, request, **kwargs)