import json
from django.http import JsonResponse
from alerts.models import Alert, Table, Waiter, WaiterCall
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from orders.models import Order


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
        if alert_type == "order":
            # Order type alerts are deleted on order set to served
            # Stop trying to access alert objects after they get deleted here, I've had to change this twice...

            if request.user.is_authenticated:
                order = alert.order_item
                order.status = "SERVED"
                order.save()


        elif alert_type == "waiter":
            waiter_call = get_object_or_404(WaiterCall, id=alert_id)

            if request.user.is_authenticated:
                waiter_call.is_resolved = True
                waiter_call.save()

        return redirect("alerts:index")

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

def unpaid_tables(request):
    """
    Display tables that have orders served but not yet paid.
    """

    unpaid_orders = Order.objects.filter(status="SERVED")

    tables = sorted(set(order.table for order in unpaid_orders))

    return render(request, "alerts/unpaid_tables.html", {
        "tables": tables
    })



@login_required(login_url="/")
def resolve_alert(request, alert_id):
    alert = get_object_or_404(Alert, id=alert_id)
    alert.save()

    return redirect("alerts:index")

def call_waiter(request):
    if request.method == "POST":
        data = json.loads(request.body)
        table_number = data.get("table_number")

        if table_number:
            WaiterCall.objects.create(table_number=int(table_number))
            return JsonResponse({"success": True})

    return JsonResponse({"success": False}, status=400)
