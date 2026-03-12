from decimal import Decimal
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.db import models

class MenuItem(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2, default=(Decimal("0.00")), validators=[MinValueValidator(Decimal("0.00"))])
    cost = models.DecimalField(max_digits=6, decimal_places=2, default=(Decimal("0.00")), validators=[MinValueValidator(Decimal("0.00"))])
    calories = models.PositiveIntegerField()
    available = models.BooleanField(default=True)
    
    # NEW FEILDS FOR ISSUE5 TASK1
    allergies = models.CharField(max_length=255, blank=True, help_text="e.g. Peanuts, Gluten")
    is_vegetarian = models.BooleanField(default=False)
    is_vegan = models.BooleanField(default=False)

    # Image field for menu item
    image = models.ImageField(upload_to='menu_images/', blank=True, null=True)

    def clean(self):
        super().clean()
        if self.price is None or self.cost is None:
            return 
        if self.price < Decimal("2.5") * self.cost:
            raise ValidationError({"price": "price must yield at least a 60% profit margin"})

    def __str__(self) -> str:
        return self.name