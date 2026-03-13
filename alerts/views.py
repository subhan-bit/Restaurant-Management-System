import json
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Alert, WaiterCall
from orders.models import Order


def index(request):
    if request.method == "POST":
        alert_id = request.POST.get("alert_id")
        alert_type = request.POST.get("alert_type")

        if alert_type == "order":
            alert = get_object_or_404(Alert, id=alert_id)

            if request.user.is_authenticated:
                order = alert.order_item
                order.status = "SERVED"
                order.save()

                alert.resolved = True
                alert.save()

        elif alert_type == "waiter":
            waiter_call = get_object_or_404(WaiterCall, id=alert_id)

            if request.user.is_authenticated:
                waiter_call.is_resolved = True
                waiter_call.save()

        return redirect("alerts:index")

    order_alerts = Alert.objects.filter(resolved=False)
    waiter_alerts = WaiterCall.objects.filter(is_resolved=False)

    combined_alerts = sorted(
        list(order_alerts) + list(waiter_alerts),
        key=lambda x: x.created_at,
        reverse=True
    )

    return render(request, "alerts/index.html", {
        "alerts": combined_alerts
    })

def unpaid_tables(request):
    """
    Display tables that have orders served but not yet paid.
    """

    unpaid_orders = Order.objects.filter(status="SERVED")

    tables = sorted(set(order.table_number for order in unpaid_orders))

    return render(request, "alerts/unpaid_tables.html", {
        "tables": tables
    })



@login_required(login_url="/")
def resolve_alert(request, alert_id):
    alert = get_object_or_404(Alert, id=alert_id)
    alert.resolved = True
    alert.save()

    return redirect("alerts:index")


def call_waiter(request):
    if request.method == "POST":
        data = json.loads(request.body)
        table_number = data.get("table_number")

        if table_number:
            WaiterCall.objects.create(table_number=table_number)
            return JsonResponse({"success": True})

    return JsonResponse({"success": False}, status=400)
