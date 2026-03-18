from django.contrib import admin
from .models import MenuItem, Ingredient

# Register the new Ingredient model so you can create "Cheese", "Bacon", etc.
@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ("name", "extra_price")
    search_fields = ("name",)

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "cost", "calories", "available")
    list_filter = ("available", "is_vegan", "is_vegetarian")
    search_fields = ("name",)
    # This allows you to select ingredients easily in a filter box
    filter_horizontal = ("customizable_ingredients",)