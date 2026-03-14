import json
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from alerts.models import Alert, Table, Waiter, WaiterCall


@login_required
def index(request):
    try:
        waiter = Waiter.objects.get(user=request.user)
    except Waiter.DoesNotExist:
        waiter = None

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "claim":
            table_id = request.POST.get("table_id")
            table = Table.objects.get(id=table_id)
            if table.current_waiter is None:
                table.current_waiter = waiter
                table.save()

        elif action == "release":
            table_id = request.POST.get("table_id")
            table = Table.objects.get(id=table_id)
            if table.current_waiter == waiter:
                table.current_waiter = None
                table.save()

        else:
            alert_type = request.POST.get("alert_type")
            alert_id = request.POST.get("alert_id")

            if alert_type == "order":
                alert = Alert.objects.get(id=alert_id)
                alert.order_item.status = "SERVED"
                alert.order_item.save()

            elif alert_type == "waiter":
                alert = WaiterCall.objects.get(id=alert_id)
                alert.is_resolved = True
                alert.save()

        return redirect("/alerts/")

    order_alerts = Alert.objects.all()
    waiter_alerts = WaiterCall.objects.filter(is_resolved=False)
    alerts = sorted(
        list(order_alerts) + list(waiter_alerts),
        key=lambda x: x.created_at,
        reverse=True
    )
    assigned_tables = Table.objects.filter(current_waiter__isnull=False).select_related('current_waiter__user')
    free_tables = Table.objects.filter(current_waiter__isnull=True)
    my_tables = Table.objects.filter(current_waiter=waiter) if waiter else []

    return render(request, "alerts/index.html", {
        "alerts": alerts,
        "assigned_tables": assigned_tables,
        "free_tables": free_tables,
        "my_tables": my_tables,
        "waiter": waiter,
    })

def call_waiter(request):
    if request.method == "POST":
        data = json.loads(request.body)
        table_number = data.get("table_number")

        if table_number:
            WaiterCall.objects.create(table_number=int(table_number))
            return JsonResponse({"success": True})

    return JsonResponse({"success": False}, status=400)