from .models import Alert
from django.contrib import admin
from .models import Alert, Table, Waiter, TableAssignemnt

# Register your models here.
admin.site.register(Alert)
admin.site.register(Table)
admin.site.register(Waiter)
admin.site.register(TableAssignemnt)