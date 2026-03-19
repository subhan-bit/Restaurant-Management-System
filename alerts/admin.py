from django.contrib import admin
from .models import Alert, Table, Waiter, WaiterCall, TableAssignment

# Register your models here.
admin.site.register(Alert)
admin.site.register(Table)
admin.site.register(Waiter)
admin.site.register(WaiterCall)
admin.site.register(TableAssignment)