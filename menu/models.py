from django.db import models

class MenuItem(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    calories = models.PositiveIntegerField()
    available = models.BooleanField(default=True)
    
    # NEW FEILDS FOR ISSUE5 TASK1
    allergies = models.CharField(max_length=255, blank=True, help_text="e.g. Peanuts, Gluten")
    is_vegetarian = models.BooleanField(default=False)
    is_vegan = models.BooleanField(default=False)

    # Image field for menu item
    image = models.ImageField(upload_to='menu_images/', blank=True, null=True)

    def __str__(self) -> str:
        return self.name