from django.contrib import admin
from .models import MenuItem


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "cost", "calories", "available")
    list_filter = ("available",)
    search_fields = ("name",)
